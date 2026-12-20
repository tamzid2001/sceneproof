# System models

Originally the engine paired a scene with a verifier, approval ledger and optional explanation. The review package adds deterministic inspection and contrast paths. Optional providers remain on the original path.

## Context

```mermaid
flowchart LR
    R["Reviewer"]
    A["Scene author"]
    T["Simulation researcher"]
    H["Human approver"]
    subgraph Local system boundary
    S("SceneProof")
    end
    R -->|imported layout| S
    S -->|explanations| R
    A -->|edits and geometry| S
    S -->|advisory diagnostics| A
    T -->|assumptions and comparisons| S
    S -->|quantitative evidence| T
    H -->|explicit decision| S
    S -->|intervention scope| H
```

## Data flow diagram, Level 0

```mermaid
flowchart TB
    R["Reviewer"]
    A["Scene author"]
    T["Simulation researcher"]
    H["Human approver"]
    P1("1. Inspect stage")
    R -->|import| P1
    P1 -->|bay geometry| R
    P2("2. Resolve bearings")
    A -->|objects| P2
    P2 -->|strips| A
    P3("3. Check ideal loads")
    T -->|loads| P3
    P3 -->|reactions| T
    P4("4. Plan bays")
    A -->|sizes| P4
    P4 -->|cut list| A
    P5("5. Refer to objects")
    R -->|expression| P5
    P5 -->|identities| R
    P6("6. Bound measurement effects")
    T -->|observations| P6
    P6 -->|bounds| T
    P7("7. Approve exact change")
    H -->|authorization| P7
    P7 -->|scope| H
    D7[("Engine ledger")]
    P7 -->|decision| D7
    P8("8. Contrast outcomes")
    T -->|scene pair| P8
    P8 -->|changes| T
    P9("9. Check a claim")
    R -->|claims| P9
    P9 -->|defects| R
    P10("10. Review locally")
    R -->|file selection| P10
    P10 -->|report| R
    D10[("Scene file")]
    D10 -->|JSON| P10
```

All stores shown are logical. A process can use in-memory state or a caller-owned file as described in the design.

## Level 1 data flow for approve exact change

```mermaid
flowchart LR
    H["Human approver"]
    H -->|authorization| S1("7.1 Resolve object kind")
    S1 -->|canonical proposal| S2("7.2 Bind full scope")
    S2 -->|decision key| S3("7.3 Check stored decision")
    S3 -->|authorization| S4("7.4 Apply and verify")
    S4 -->|scope| H
    D[("Engine ledger")]
    S4 -->|decision| D
```


## Level 1 data flow for review locally

```mermaid
flowchart LR
    R["Reviewer"]
    R -->|file selection| S1("10.1 Check size and names")
    S1 -->|document| S2("10.2 Interpret normalized geometry")
    S2 -->|scene| S3("10.3 Verify and inspect")
    S3 -->|proof and diagnostics| S4("10.4 Project report")
    S4 -->|report| R
    D[("Scene file")]
    D -->|JSON| S1
```


## Logical entity relationships

```mermaid
erDiagram
    SCENE ||--o{ BODY : contains
    SCENE ||--o| VERDICT : receives
    VERDICT ||--o{ VIOLATION : lists
    SCENE ||--o{ EDIT : anchors
    EDIT ||--o{ DECISION : scopes
    SCENE {
      string scene_ref PK
      string name
      int seed
    }
    BODY {
      string scene_ref PK,FK
      string name PK
      string kind
      float x
      float y
      float w
      float h
    }
    VERDICT {
      string scene_ref PK,FK
      boolean feasible
      float score
    }
    VIOLATION {
      string scene_ref PK,FK
      int position PK
      string rule
      float severity
      tuple objects
    }
    EDIT {
      string scope PK
      string scene_ref FK
      string action
      string target
      float dx
      float dy
      float w
      float h
      string kind
    }
    DECISION {
      string scope FK
      int ledger_index PK
      string approver
      boolean approved
    }
```

## Use cases

```mermaid
flowchart LR
    R["Reviewer"]
    A["Scene author"]
    T["Simulation researcher"]
    H["Human approver"]
    subgraph SceneProof
    U1(["Inspect stage"])
    U2(["Resolve bearings"])
    U3(["Check ideal loads"])
    U4(["Plan bays"])
    U5(["Refer to objects"])
    U6(["Bound measurement effects"])
    U7(["Approve exact change"])
    U8(["Contrast outcomes"])
    U9(["Check a claim"])
    U10(["Review locally"])
    end
    R --> U1
    A --> U2
    T --> U3
    A --> U4
    R --> U5
    T --> U6
    H --> U7
    T --> U8
    R --> U9
    R --> U10
```

| Use case | Preconditions | Main flow | Alternate flow | Postconditions |
| --- | --- | --- | --- | --- |
| Inspect stage | Finite rectangles | Split the stage at observed edges and sum cells | Report no empty rectangle | Silhouette and free space |
| Resolve bearings | Ordered heights | Build contact strips and follow lower bodies | Label ungrounded objects | Depths and gaps |
| Check ideal loads | Idealized points and positive rigidity | Solve equilibrium and flexure | Expose uplift as negative reaction | Static demonstration |
| Plan bays | Positive dimensions | Optimize bounded stock and allocation | Indicate no fitting layout | Bay plan |
| Refer to objects | Named objects | Evaluate typed descriptions on interval pairs | Keep ties or report inconsistency | Grounded references |
| Bound measurement effects | Declared error model | Integrate or enclose event geometry | Indicate unresolved overlap | Uncertainty evidence |
| Approve exact change | Known target or distinct new identity | Bind decision to normalized proposal and scene | Stop on pending or rejection | Verified intervention |
| Contrast outcomes | Two layouts | Match violations and apportion penalty | Expose identical scores | Difference explanation |
| Check a claim | Native verdict available | Compare structured claims and retain witnesses | List missing or extra claims | Witness report |
| Review locally | Bounded UTF8 text | Read, verify and compose inspection packet | Reject invalid input | JSON and exit status |

## Classes and module dependencies

```mermaid
classDiagram
    class Scene {
      +str id
      +tuple objects
      +int seed
      +get()
      +fingerprint()
    }
    class SceneObject {
      +str id
      +str kind
      +float x
      +float y
      +float w
      +float h
      +overlap_area()
    }
    class Verdict {
      +bool feasible
      +float score
      +tuple violations
      +to_dict()
    }
    class Intervention {
      +str action
      +str object_id
      +float dx
      +float dy
      +sensitive()
    }
    class Engine {
      +Ledger ledger
      +ApprovalGate gate
      +run()
    }
    class Ledger {
      +list entries
      +append()
      +verify_chain()
    }
    class ApprovalGate {
      +dict decisions
      +request()
      +decide()
    }
    class constraints {
      <<module>>
      +verify()
      +_stack_path()
    }
    class cli {
      <<module>>
      +main()
    }
    class geometry {
      <<module>>
      +index()
      +box()
    }
    class Violation {
      +str rule
      +tuple objects
      +float severity
    }
    class section {
      <<module>>
      +pixel_scene()
      +sealed_voids()
      +partition_match()
    }
    class bearing {
      <<module>>
      +bearing_map()
      +floor_partition()
      +corbel_reach()
    }
    class beam {
      <<module>>
      +two_bearings()
      +pad_fit()
      +cantilever_stock()
    }
    class bay {
      <<module>>
      +free_rails()
      +lift_chain()
      +retrieval_cost()
    }
    class referring {
      <<module>>
      +relation_table()
      +spatial_converse()
      +utterance()
    }
    class tolerance {
      <<module>>
      +collision_envelope()
      +anchor_fit()
      +consensus_box()
    }
    class edits {
      <<module>>
      +proposal()
      +frozen_regions()
      +intent_receipt()
    }
    class effects {
      <<module>>
      +violation_diff()
      +influence_cone()
      +score_alias()
    }
    class claims {
      <<module>>
      +bound_witness()
      +claim_sheet()
      +consistency_panel()
    }
    class review {
      <<module>>
      +neighbor_retention()
      +identity_key()
      +stage_ruler()
    }
    Scene o-- SceneObject
    Verdict *-- Violation
    Engine *-- Ledger
    Engine *-- ApprovalGate
    ApprovalGate --> Ledger
    Engine ..> constraints
    Engine ..> edits
    Engine ..> Intervention
    constraints ..> Verdict
    cli ..> Engine
    cli ..> review
    geometry ..> Scene
    review ..> section
    review ..> claims
    review ..> effects
    review ..> referring
    claims ..> constraints
    claims ..> effects
    effects ..> edits
    effects ..> bearing
    referring ..> bearing
    tolerance ..> bearing
    section ..> geometry
    bearing ..> geometry
    beam ..> geometry
    bay ..> geometry
    referring ..> geometry
    tolerance ..> geometry
    edits ..> geometry
    effects ..> geometry
    claims ..> geometry
    review ..> geometry
```

## Scope a change

```mermaid
sequenceDiagram
    actor Operator
    Operator->>Engine: scene and intervention
    Engine->>Verifier: baseline
    Engine->>Edits: resolve kind and scope
    Edits-->>Engine: canonical intervention
    opt sensitive
    Engine->>Gate: decision and request
    Gate->>Ledger: append event
    Gate-->>Engine: approval state
    end
    alt permitted
    Engine->>Verifier: changed geometry
    Verifier-->>Engine: verdict
    Engine-->>Operator: report
    else blocked
    Engine-->>Operator: approval required
    end
```

## Compare files

```mermaid
sequenceDiagram
    actor Reviewer
    Reviewer->>CLI: inspect and compare
    CLI->>Review: two bounded documents
    Review->>Scene: supplied scene validation
    Scene-->>Review: normalized objects
    Review->>Effects: compare rules
    Effects->>Verifier: evaluate both scenes
    Verifier-->>Effects: violations
    Effects-->>Review: contribution table
    Review-->>CLI: packet
    CLI-->>Reviewer: JSON and exit status
```

## State transitions

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Pending : decision absent
    Requested --> Approved : exact decision
    Requested --> Rejected : denial
    Pending --> Requested : resubmit
    Rejected --> Requested : reconsider
    Approved --> Applied : apply
    Applied --> Verified : recompute
    Verified --> [*]
```

## Activity flow

```mermaid
flowchart TD
    A[Read local files] --> B{Unique valid documents?}
    B -->|no| C[Input error]
    B -->|yes| D[Split geometry at edges]
    D --> E[Integrate rectangle cells]
    E --> F[Resolve contact depths]
    F --> G[Run native verdict]
    G --> H{Second scene?}
    H -->|no| I[Format packet]
    H -->|yes| J[Match rule witnesses]
    J --> K[Allocate clipped penalties]
    K --> I
```

scene_ref denotes a logical scene instance. Only sensitive edits carry the illustrated approval scope. The human actor supplies a name and decision through the operator interface. The service does not establish identity. Original provider calls remain outside the offline inspection boundary.
