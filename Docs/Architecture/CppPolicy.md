# C++ Policy

Phase 6 adds the `RecordShop` runtime module for the asynchronous NPC reaction request and reply lifecycle. The existing Blueprint GameFlow still owns recommendation scores, history, player progression, and animation. See the [Phase 6 integration report](Phase6LLMNPCIntegrationReport.md).

As more systems need native code, the intended organization is:

```text
Source/RecordShop/
├── Core/
├── Characters/
├── Interaction/
├── Systems/
│   ├── Dialogue/
│   ├── Recommendation/
│   ├── Turntable/
│   └── Customer/
├── Data/
├── AI/
└── UI/
```

Create this physical tree only as part of the normal Unreal C++ module-creation workflow.

