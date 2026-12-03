#pragma once

#include "CoreMinimal.h"
#include "Interfaces/IHttpRequest.h"
#include "Subsystems/WorldSubsystem.h"
#include "RecordShopNpcReaction.generated.h"

class UAnimMontage;

UCLASS()
class RECORDSHOP_API URecordShopNpcReaction : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category = "RecordShop|NPC")
    static void BeginNpcReaction(
        UObject* Flow, FName VisitId, FName CustomerId, int32 VisitNumber, FName RecordId,
        FName Grade, const TMap<FString, FString>& RecordTitles);

    UFUNCTION(BlueprintCallable, Category = "RecordShop|NPC")
    static void FinishNpcReaction(UObject* Flow);

    UFUNCTION(BlueprintCallable, Category = "RecordShop|NPC")
    static void InvalidateNpcSelection(UObject* Flow, FName RecordId);

    UFUNCTION(BlueprintCallable, Category = "RecordShop|NPC")
    static void ResetNpcReaction(UObject* Flow, bool bNewSession);

    UFUNCTION(BlueprintPure, Category = "RecordShop|NPC", meta = (WorldContext = "WorldContextObject"))
    static FString ResolveNpcReaction(
        const UObject* WorldContextObject, FName VisitId, FName RecordId, FName Grade,
        const FString& Fallback, const FString& Heading, const FString& ActionFirst);

    UFUNCTION(BlueprintPure, Category = "RecordShop|NPC", meta = (WorldContext = "WorldContextObject"))
    static FString ResolveNpcResult(
        const UObject* WorldContextObject, FName VisitId, FName RecordId, FName Grade,
        const FString& Fallback, const FString& Heading, const FString& ActionFirst,
        const FString& NarrativeTail);

    UFUNCTION(BlueprintPure, Category = "RecordShop|NPC")
    static UAnimMontage* ResolveNpcMontage(UObject* Customer, FName Grade, UAnimMontage* Fallback);

    virtual void Deinitialize() override;

private:
    void CancelRequest();
    void ClearVisit();

    FString SessionId;
    FName ActiveVisit;
    FName ActiveRecord;
    FName ActiveGrade;
    FString Comparison;
    FString PendingChoice;
    FString DisplayChoice;
    FString PendingSay;
    FString DisplaySay;
    FString ReplySource;
    TWeakObjectPtr<UObject> ActiveCustomer;
    TWeakObjectPtr<UAnimMontage> PendingMontage;
    TWeakObjectPtr<UAnimMontage> DisplayMontage;
    double StartedAt = 0.0;
    double ArrivedAt = 0.0;
    TSet<FName> StartedVisits;
    FHttpRequestPtr Request;
    bool bFinished = false;
};
