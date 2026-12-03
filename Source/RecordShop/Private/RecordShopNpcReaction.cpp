#include "RecordShopNpcReaction.h"

#include "Dom/JsonObject.h"
#include "HttpModule.h"
#include "Interfaces/IHttpResponse.h"
#include "Misc/ConfigCacheIni.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/UnrealType.h"

DEFINE_LOG_CATEGORY_STATIC(LogRecordShopNpc, Log, All);

namespace
{
    constexpr int32 MaxReplyBytes = 1024;

    URecordShopNpcReaction* FindReaction(const UObject* Context)
    {
        UWorld* World = IsValid(Context) ? Context->GetWorld() : nullptr;
        return World ? World->GetSubsystem<URecordShopNpcReaction>() : nullptr;
    }

    template <typename Property>
    auto ReadHistoryField(const UObject* Entry, FName Name)
    {
        using Value = typename Property::TCppType;
        const Property* Field = FindFProperty<Property>(Entry->GetClass(), Name);
        return Field ? Field->GetPropertyValue_InContainer(Entry) : Value{};
    }

    int32 GradeIndex(FName Grade)
    {
        if (Grade == TEXT("BEST")) return 0;
        if (Grade == TEXT("GOOD")) return 1;
        return Grade == TEXT("POOR") ? 2 : INDEX_NONE;
    }

    FString Remember(FName Customer, const FString& Title, FName PriorGrade, FName Grade)
    {
        const TCHAR* Prior[] = {TEXT("딱 맞았고"), TEXT("조금 맞았고"), TEXT("마음에 덜 맞았고")};
        const TCHAR* Endings[4][3] = {
            {TEXT("딱 맞는군"), TEXT("맞는 구석이 있네"), TEXT("내가 찾던 쪽은 아니군")},
            {TEXT("딱 맞아요"), TEXT("맞는 구석이 있어요"), TEXT("제가 찾던 쪽과 달라요")},
            {TEXT("잘 맞네요"), TEXT("맞는 데가 있네요"), TEXT("제가 찾던 결은 아니에요")},
            {TEXT("잘 맞습니다"), TEXT("맞는 구석은 있습니다"), TEXT("제가 찾던 소리와 다릅니다")}
        };
        const FString Name = Customer.ToString();
        const int32 Voice = Name.Len() == 1 ? Name[0] - TCHAR('A') : INDEX_NONE;
        const int32 PriorIndex = GradeIndex(PriorGrade);
        const int32 CurrentIndex = GradeIndex(Grade);
        if (Voice < 0 || Voice >= UE_ARRAY_COUNT(Endings) || PriorIndex < 0 || CurrentIndex < 0)
        {
            return {};
        }
        return FString::Printf(TEXT("지난번 〈%s〉은 %s, 오늘 판은 %s."), *Title, Prior[PriorIndex], Endings[Voice][CurrentIndex]);
    }

    FString ParseReply(
        const FString& Body, const FString& SessionId, FName VisitId, FName RecordId, bool bHasHistory)
    {
        TSharedPtr<FJsonObject> Json;
        if (Body.IsEmpty() || Body.Len() > MaxReplyBytes ||
            !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Body), Json) || !Json.IsValid() ||
            Json->Values.Num() != 5)
        {
            return {};
        }
        const auto Matches = [&Json](const TCHAR* Key, const FString& Expected)
        {
            const TSharedPtr<FJsonValue> Value = Json->TryGetField(Key);
            return Value && Value->Type == EJson::String && Value->AsString().Equals(Expected, ESearchCase::CaseSensitive);
        };
        if (!Matches(TEXT("session_id"), SessionId) || !Matches(TEXT("visit_id"), VisitId.ToString()) ||
            !Matches(TEXT("record_id"), RecordId.ToString()) || !Matches(TEXT("expression_id"), TEXT("default")))
        {
            return {};
        }
        if (Matches(TEXT("response_id"), TEXT("music_first")))
        {
            return TEXT("music_first");
        }
        const TCHAR* Alternate = bHasHistory ? TEXT("memory_first") : TEXT("action_first");
        return Matches(TEXT("response_id"), Alternate) ? FString(Alternate) : FString();
    }

    bool IsConfiguredEndpoint(const FString& Endpoint)
    {
        if (Endpoint.Len() > 512 || !Endpoint.EndsWith(TEXT("/v1/npc-reaction"), ESearchCase::CaseSensitive) ||
            Endpoint.Contains(TEXT("@")) || Endpoint.Contains(TEXT("?")) || Endpoint.Contains(TEXT("#")) ||
            Endpoint.Contains(TEXT("\\")) || Endpoint.Contains(TEXT(" ")) || Endpoint.Contains(TEXT("\r")) ||
            Endpoint.Contains(TEXT("\n")) || Endpoint.Contains(TEXT("\t")))
        {
            return false;
        }
        if (Endpoint.StartsWith(TEXT("https://"), ESearchCase::CaseSensitive) && Endpoint.Len() > 24 && Endpoint[8] != '/')
        {
            return true;
        }
#if !UE_BUILD_SHIPPING
        return Endpoint.StartsWith(TEXT("http://127.0.0.1:"), ESearchCase::CaseSensitive);
#else
        return false;
#endif
    }
}

void URecordShopNpcReaction::BeginNpcReaction(
    UObject* Flow, FName VisitId, FName CustomerId, int32 VisitNumber, FName RecordId,
    FName Grade, const TMap<FString, FString>& RecordTitles)
{
    URecordShopNpcReaction* State = FindReaction(Flow);
    if (!State || VisitId.IsNone() || CustomerId.IsNone() || VisitNumber < 1 || VisitNumber > 3 ||
        GradeIndex(Grade) == INDEX_NONE || !RecordTitles.Contains(RecordId.ToString()) ||
        State->StartedVisits.Contains(VisitId))
    {
        return;
    }

    State->ClearVisit();
    State->StartedVisits.Add(VisitId);
    FString Endpoint = FPlatformMisc::GetEnvironmentVariable(TEXT("RECORDSHOP_LLM_URL"));
    if (Endpoint.IsEmpty())
    {
        GConfig->GetString(TEXT("RecordShop.LLM"), TEXT("Endpoint"), Endpoint, GGameIni);
    }
    const FString Invite = FPlatformMisc::GetEnvironmentVariable(TEXT("RECORDSHOP_PLAYTEST_CODE"));
    if (!IsConfiguredEndpoint(Endpoint) || Invite.Len() < 24 || Invite.Len() > 128 ||
        Invite.Contains(TEXT("\r")) || Invite.Contains(TEXT("\n")))
    {
        return;
    }

    TArray<TSharedPtr<FJsonValue>> Prior;
    if (VisitNumber > 1)
    {
        const FArrayProperty* History = FindFProperty<FArrayProperty>(Flow->GetClass(), TEXT("RecommendationHistory"));
        const FObjectPropertyBase* EntryType = History ? CastField<FObjectPropertyBase>(History->Inner) : nullptr;
        if (!EntryType)
        {
            return;
        }

        // The Blueprint still owns the history; take only this customer's completed earlier visits.
        FScriptArrayHelper Entries(History, History->ContainerPtrToValuePtr<void>(Flow));
        Prior.SetNum(VisitNumber - 1);
        for (int32 Index = 0; Index < Entries.Num(); ++Index)
        {
            const UObject* Entry = EntryType->GetObjectPropertyValue(Entries.GetRawPtr(Index));
            if (!IsValid(Entry) || ReadHistoryField<FNameProperty>(Entry, TEXT("CustomerID")) != CustomerId)
            {
                continue;
            }
            const int32 Number = ReadHistoryField<FIntProperty>(Entry, TEXT("VisitNumber"));
            if (Number < 1 || Number >= VisitNumber)
            {
                continue;
            }
            const FName Heard = ReadHistoryField<FNameProperty>(Entry, TEXT("RecordID"));
            const FName Outcome = ReadHistoryField<FNameProperty>(Entry, TEXT("RecommendationResult"));
            const FString* Title = RecordTitles.Find(Heard.ToString());
            if (!Title || GradeIndex(Outcome) == INDEX_NONE || Prior[Number - 1].IsValid())
            {
                return;
            }
            const TSharedRef<FJsonObject> Memory = MakeShared<FJsonObject>();
            Memory->SetNumberField(TEXT("visit_number"), Number);
            Memory->SetStringField(TEXT("record_id"), Heard.ToString());
            Memory->SetStringField(TEXT("grade"), Outcome.ToString());
            Prior[Number - 1] = MakeShared<FJsonValueObject>(Memory);
            if (Number == VisitNumber - 1)
            {
                State->Comparison = Remember(CustomerId, *Title, Outcome, Grade);
            }
        }
        if (Prior.Contains(nullptr) || State->Comparison.IsEmpty())
        {
            return;
        }
    }
    if (State->SessionId.IsEmpty())
    {
        State->SessionId = FGuid::NewGuid().ToString(EGuidFormats::Digits).ToLower();
    }
    State->ActiveVisit = VisitId;
    State->ActiveRecord = RecordId;
    State->ActiveGrade = Grade;

    const TSharedRef<FJsonObject> Observation = MakeShared<FJsonObject>();
    Observation->SetStringField(TEXT("session_id"), State->SessionId);
    Observation->SetStringField(TEXT("visit_id"), VisitId.ToString());
    Observation->SetStringField(TEXT("record_id"), RecordId.ToString());
    Observation->SetStringField(TEXT("grade"), Grade.ToString());
    Observation->SetArrayField(TEXT("history"), Prior);
    FString Body;
    FJsonSerializer::Serialize(Observation, TJsonWriterFactory<>::Create(&Body));

    const FHttpRequestRef Http = FHttpModule::Get().CreateRequest();
    Http->SetURL(Endpoint);
    Http->SetVerb(TEXT("POST"));
    Http->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
    Http->SetHeader(TEXT("Authorization"), TEXT("Bearer ") + Invite);
    Http->SetTimeout(8.0f);
    Http->SetContentAsString(Body);
    State->Request = Http;
    const double Started = FPlatformTime::Seconds();
    Http->OnProcessRequestComplete().BindWeakLambda(State,
        [State, Started](FHttpRequestPtr Completed, FHttpResponsePtr Reply, bool bConnected)
        {
            if (State->Request != Completed || State->bFinished)
            {
                return;
            }
            State->Request.Reset();
            const int32 Status = Reply.IsValid() ? Reply->GetResponseCode() : 0;
            if (bConnected && Status == 200 && Reply->GetContent().Num() <= MaxReplyBytes)
            {
                State->PendingChoice = ParseReply(Reply->GetContentAsString(), State->SessionId,
                    State->ActiveVisit, State->ActiveRecord, !State->Comparison.IsEmpty());
            }
            UE_LOG(LogRecordShopNpc, Display, TEXT("NPC reply status=%d valid=%d elapsed_ms=%.0f"),
                Status, !State->PendingChoice.IsEmpty(), (FPlatformTime::Seconds() - Started) * 1000.0);
        });
    if (!Http->ProcessRequest())
    {
        State->CancelRequest();
    }
}

void URecordShopNpcReaction::CancelRequest()
{
    if (Request.IsValid())
    {
        const FHttpRequestPtr InFlight = MoveTemp(Request);
        InFlight->OnProcessRequestComplete().Unbind();
        InFlight->CancelRequest();
    }
}

void URecordShopNpcReaction::ClearVisit()
{
    CancelRequest();
    ActiveVisit = NAME_None;
    ActiveRecord = NAME_None;
    ActiveGrade = NAME_None;
    Comparison.Reset();
    PendingChoice.Reset();
    DisplayChoice.Reset();
    bFinished = false;
}

void URecordShopNpcReaction::FinishNpcReaction(UObject* Flow)
{
    URecordShopNpcReaction* State = FindReaction(Flow);
    if (State && !State->bFinished)
    {
        State->bFinished = true;
        State->DisplayChoice = MoveTemp(State->PendingChoice);
        State->CancelRequest();
        if (!State->ActiveVisit.IsNone())
        {
            UE_LOG(LogRecordShopNpc, Display, TEXT("NPC result source=%s"),
                State->DisplayChoice.IsEmpty() ? TEXT("fallback") : TEXT("backend"));
        }
    }
}

void URecordShopNpcReaction::ResetNpcReaction(UObject* Flow, bool bNewSession)
{
    if (URecordShopNpcReaction* State = FindReaction(Flow))
    {
        State->ClearVisit();
        if (bNewSession)
        {
            State->StartedVisits.Reset();
            State->SessionId.Reset();
        }
    }
}

FString URecordShopNpcReaction::ResolveNpcReaction(
    const UObject* WorldContextObject, FName VisitId, FName RecordId, FName Grade,
    const FString& Fallback, const FString& Heading, const FString& ActionFirst)
{
    const URecordShopNpcReaction* State = FindReaction(WorldContextObject);
    if (!State || !State->bFinished || State->DisplayChoice.IsEmpty() || State->ActiveVisit != VisitId ||
        State->ActiveRecord != RecordId || State->ActiveGrade != Grade)
    {
        return Fallback;
    }
    if (State->DisplayChoice == TEXT("action_first") && !ActionFirst.IsEmpty())
    {
        return Heading + TEXT("\n") + ActionFirst;
    }
    if (State->DisplayChoice == TEXT("memory_first") && !State->Comparison.IsEmpty())
    {
        const FString Prefix = Heading + TEXT("\n");
        return Fallback.StartsWith(Prefix) ? Prefix + State->Comparison + TEXT("\n") + Fallback.RightChop(Prefix.Len()) : Fallback;
    }
    return State->Comparison.IsEmpty() ? Fallback : Fallback + TEXT("\n") + State->Comparison;
}

void URecordShopNpcReaction::Deinitialize()
{
    ClearVisit();
    Super::Deinitialize();
}
