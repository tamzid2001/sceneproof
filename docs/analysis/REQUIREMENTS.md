# Requirements and acceptance evidence

Each row defines one independently useful outcome. The class gives the primary functional or quality requirement. The tests exercise the behavior, including shared acceptance scenarios. Statistical findings depend on the supplied data.

These are local scene diagnostics, with a separate test group per module. Analytic models use normalized coordinates or consistent classroom units supplied by the caller. The simulated geometry and verdict are not physical certification.

## Section

[Implementation](../../src/sceneproof/section.py) · [Acceptance tests](../../tests/test_sceneproof_section.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3331 | Functional | Import top-origin pixel rectangles into a bottom-origin SceneProof stage with explicit viewport crop coordinates | `pixel_scene` | `test_solid` |
| 3332 | Functional | Partition the continuous stage into disjoint cells carrying every occupying object identity | `occupancy_cells` | `test_solid` |
| 3333 | Functional | Recover occupied area by exact multiplicity without double counting triple intersections | `coverage_area` | `test_solid` |
| 3334 | Functional | Extract oriented exposed edge segments of the combined solid profile excluding internal seams | `exposed_faces` | `test_solid` |
| 3335 | Functional | Detect enclosed free pockets and their bounding objects via open-face connectivity | `sealed_voids` | `test_void` |
| 3336 | Functional | Find a largest completely empty axis-aligned rectangle in the continuous stage | `max_bay` | `test_solid` |
| 3337 | Functional | Decompose a layout into an axis-cut slicing tree or expose an inseparable object core | `guillotine` | `test_void` |
| 3338 | Functional | Recover an upper envelope identifying which object is first encountered in every vertical drop lane | `skyline` | `test_solid` |
| 3339 | Functional | Locate the area centroid and second moments of the union silhouette including overlaps | `section_moments` | `test_solid` |
| 3340 | Functional | Compare two scene annotations by exact stage area for each pair of possibly overlapping semantic labels | `partition_match` | `test_solid` |

## Bearing

[Implementation](../../src/sceneproof/bearing.py) · [Acceptance tests](../../tests/test_sceneproof_bearing.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3341 | Functional | Resolve actual horizontal contact strips including simultaneous bearing owners and ground | `bearing_map` | `test_arch` |
| 3342 | Functional | Distinguish floating support chains from rooted stacks and recover the full interval of rooted depths | `grounded_routes` | `test_arch` |
| 3343 | Functional | Locate unsupported underside spans and distinguish internal bridges from end overhangs | `bridge_span` | `test_arch` |
| 3344 | Functional | Allocate horizontal support credit among grounded contacts by integrating equal shares over multiply claimed strips | `contact_quality` | `test_arch` |
| 3345 | Functional | Identify which floor footprints share loads through a spanning structure and partition the remaining independent bases | `floor_partition` | `test_arch` |
| 3346 | Functional | Predict order-independent vertical settling rounds after a gap opens under a rigid group | `drop_waves` | `test_settle` |
| 3347 | Functional | Minimize the number of stocked shims needed to fill prescribed integer gaps exactly | `shim_plan` | `test_arch` |
| 3348 | Functional | Derive unobstructed vertical column locations connecting an elevated target directly to floor with a required footprint | `pillar_fit` | `test_arch` |
| 3349 | Functional | Identify vertical joints that align across successive masonry courses instead of being staggered | `seam_stagger` | `test_arch` |
| 3350 | Functional | Compute the maximal stable cumulative overhang for a freely offset stack of identical-width blocks with unequal masses | `corbel_reach` | `test_arch` |

## Beam

[Implementation](../../src/sceneproof/beam.py) · [Acceptance tests](../../tests/test_sceneproof_beam.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3351 | Functional | Solve signed reactions at two shelf supports including loads acting on projecting ends | `two_bearings` | `test_beam` |
| 3352 | Functional | Recover shear segments and internal moment extrema of a shelf from point force locations | `beam_diagram` | `test_beam` |
| 3353 | Functional | Predict idealized shelf deflection at arbitrary probes from the simply supported point-load solution | `elastic_profile` | `test_beam` |
| 3354 | Functional | Recover a nonnegative linear or triangular contact pressure profile consistent with load eccentricity | `pressure_patch` | `test_pads` |
| 3355 | Functional | Infer rigid shelf displacement and active compressive springs from heterogeneous pad heights and stiffnesses under vertical translation | `pad_fit` | `test_pads` |
| 3356 | Functional | Derive the extra load capacity at a chosen shelf location before either bearing unloads | `tip_payload` | `test_beam` |
| 3357 | Functional | Solve tensile forces for a suspended scene marker held by two inclined lines | `hanger_split` | `test_pads` |
| 3358 | Functional | Find the vertical reaction and shim lift at a third prop needed to meet a specified shelf displacement | `jack_height` | `test_beam` |
| 3359 | Functional | Infer the interval of possible point load locations from independent bounded left and right scale readings | `reaction_inverse` | `test_beam` |
| 3360 | Functional | Choose a minimum-area rectangular stock section meeting analytic strength and sag limits in a cantilever illustration | `cantilever_stock` | `test_beam` |

## Bay

[Implementation](../../src/sceneproof/bay.py) · [Acceptance tests](../../tests/test_sceneproof_bay.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3361 | Functional | Derive unobstructed horizontal seating runs at a specified existing surface and clearance height | `free_rails` | `test_modes` |
| 3362 | Functional | Synthesize minimum-height shelf levels on a discrete mounting grid under indivisible ordered row requirements | `rack_pitch` | `test_modes` |
| 3363 | Functional | Choose internal bay dividers on permitted holes to isolate sorted groups with balanced compartment widths | `divider_cuts` | `test_modes` |
| 3364 | Functional | Compute an exact two-orientation mixed-row pallet capacity under a single horizontal split | `pallet_fill` | `test_modes` |
| 3365 | Functional | Compute the exact horizontal pickup interval for vertically extracting a sliding part under overhead clutter | `lift_chain` | `test_modes` |
| 3366 | Functional | Assign reusable temporary bays to disjoint cyclic slot exchanges with per-cycle fit constraints | `exchange_buffer` | `test_order` |
| 3367 | Functional | Find the shortest stable interleaving of two stock rows under pair-dependent spacing requirements | `shelf_merge` | `test_order` |
| 3368 | Functional | Recover the fewest uniform rails to purchase for a bounded set of shelf segments with saw kerf | `cut_list` | `test_order` |
| 3369 | Functional | Select the fewest allowed shelf bracket locations satisfying end reach and maximum unsupported span | `support_spacing` | `test_modes` |
| 3370 | Functional | Optimize product facing order to minimize expected side-access blocker removals under weighted demand | `retrieval_cost` | `test_order` |

## Referring

[Implementation](../../src/sceneproof/referring.py) · [Acceptance tests](../../tests/test_sceneproof_referring.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3371 | Functional | Materialize two-axis interval algebra including touching, partial overlap and strict enclosure for every scene pair | `relation_table` | `test_reference` |
| 3372 | Functional | Evaluate nested existential and universal geometric descriptions against scene objects without running user code | `spatial_query` | `test_reference` |
| 3373 | Functional | Resolve a ranked object group along a supplied axis while preserving exact projected ties | `ordinal_group` | `test_reference` |
| 3374 | Functional | Find a shortest conjunction of supplied spatial predicates uniquely naming a target | `distinguish` | `test_reference` |
| 3375 | Functional | Infer missing relative claims from the composition of one-dimensional interval relations and expose inconsistent cycles | `spatial_converse` | `test_algebra` |
| 3376 | Functional | Express object positions in a direction-dependent observer frame with an explicit left convention | `viewer_frame` | `test_reference` |
| 3377 | Functional | Ground a directional pointing cone on visible object centers and disclose angular ambiguity | `pointed_target` | `test_reference` |
| 3378 | Functional | Evaluate whether an object falls in a bounded strip between two landmarks with along-axis and perpendicular evidence | `between_score` | `test_reference` |
| 3379 | Functional | Select a pair of reference landmarks whose signed orientation distinguishes two confusable targets most robustly | `set_reference` | `test_reference` |
| 3380 | Usability | Generate a grounded shelf-by-shelf verbal tour with explicit isolated or suspended objects for nonvisual inspection | `utterance` | `test_reference` |

## Tolerance

[Implementation](../../src/sceneproof/tolerance.py) · [Acceptance tests](../../tests/test_sceneproof_tolerance.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3381 | Functional | Bound rectangle intersection area exactly under independent bounded translations and classify verifier threshold certainty | `collision_envelope` | `test_ranges` |
| 3382 | Functional | Compute the fraction of a uniform two-axis translation box that satisfies the native support test against a fixed object | `contact_window` | `test_ranges` |
| 3383 | Functional | Recover the set of common camera-origin offsets that bring every observed object within the stage | `bias_window` | `test_ranges` |
| 3384 | Functional | Determine the minimum pixel resolution preserving every positive annotated separation after endpoint rounding | `edge_quantization` | `test_ranges` |
| 3385 | Functional | Estimate a common axis-aligned stage scale and translation from noisy reference landmarks by minimizing worst error | `anchor_fit` | `test_ranges` |
| 3386 | Functional | Find the smallest axis-aligned measurement uncertainty that could reverse a pair's center ordering along a given direction | `identity_radius` | `test_ranges` |
| 3387 | Functional | Integrate the probability an uncertain rectangular detection lies wholly on stage under independent Gaussian center noise | `stage_probability` | `test_ranges` |
| 3388 | Functional | Calculate exact rootedness probabilities under shared uncertain supporter presence without treating convergent paths as independent | `support_posterior` | `test_shared` |
| 3389 | Functional | Derive the full distribution of positive overlap lengths for an interval undergoing bounded uniform horizontal motion | `jitter_spectrum` | `test_shared` |
| 3390 | Functional | Recover a bounded rectangle minimizing worst edge disagreement across independent annotations | `consensus_box` | `test_ranges` |

## Edits

[Implementation](../../src/sceneproof/edits.py) · [Acceptance tests](../../tests/test_sceneproof_edits.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3391 | Functional | Validate an edit against the actual scene, rejecting ambiguous identities and malformed dimensions before verification | `proposal` | `test_guard` |
| 3392 | Security | Bind a human decision to actual object sensitivity and the complete geometric proposal | `approval_scope` | `test_guard` |
| 3393 | Functional | Infer a shortest admissible elementary edit program between two labelled scenes under native rounding and ground clamping | `edit_script` | `test_reasoning` |
| 3394 | Functional | Summarize a sequence of vertical increments by net displacement and the minimum reachable final height | `clamp_history` | `test_reasoning` |
| 3395 | Functional | Prove that a proposed before and after pair preserves protected spatial zones down to object identity and clipped extent | `frozen_regions` | `test_reasoning` |
| 3396 | Functional | Compute compensating translation for a resize around a named anchor and expose unrepresentable rounding drift | `resize_pivot` | `test_reasoning` |
| 3397 | Functional | Compute exact horizontal edit intervals respecting stage bounds and the native positive overlap penalty threshold | `drag_domain` | `test_reasoning` |
| 3398 | Functional | Derive the maximum anchored two-axis enlargement factor before a neighboring rectangle incurs a violation | `stretch_domain` | `test_reasoning` |
| 3399 | Functional | Construct the minimal before-image data needed to restore object order and exact pre-edit precision after a single change | `undo_patch` | `test_reasoning` |
| 3400 | Reliability | Verify a claimed single-edit result against native geometry, immutable bystanders and the target's actual fields | `intent_receipt` | `test_reasoning` |

## Effects

[Implementation](../../src/sceneproof/effects.py) · [Acceptance tests](../../tests/test_sceneproof_effects.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3401 | Functional | Match rule witnesses across edits and separate resolved, introduced and severity-changing violations | `violation_diff` | `test_contrast` |
| 3402 | Functional | Allocate the clipped verifier score difference across changed rules by exact subset marginal contribution | `penalty_attribution` | `test_contrast` |
| 3403 | Functional | Determine the full set of severity cutoffs that can reproduce a supplied pattern of binary feasibility judgments | `verdict_regions` | `test_contrast` |
| 3404 | Functional | Construct the piecewise-linear ranking of two scene scores for all positive penalty multipliers | `cost_curve` | `test_contrast` |
| 3405 | Functional | Trace direct collision and transitive support context that can explain a scene edit's downstream rule changes | `influence_cone` | `test_contrast` |
| 3406 | Functional | Identify exactly which objects can accompany a lifted support without severing any mixed contact with a stationary base | `coupling` | `test_contrast` |
| 3407 | Functional | Detect geometric order dependence of two supplied passive-object moves or resizes and return diverging fields | `order_test` | `test_contrast` |
| 3408 | Functional | Identify the smallest viewing rectangle retaining every changed object and every changed violation participant | `contrast_rectangle` | `test_contrast` |
| 3409 | Functional | Locate every interpenetration onset and release during a continuous horizontal move using area-based verifier semantics | `threshold_crossings` | `test_contrast` |
| 3410 | Functional | Expose identical published scores that conceal materially different scene failures including zero-floor saturation | `score_alias` | `test_alias` |

## Claims

[Implementation](../../src/sceneproof/claims.py) · [Acceptance tests](../../tests/test_sceneproof_claims.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3411 | Functional | Produce a separately checkable half-plane certificate for each excursion beyond stage boundaries | `bound_witness` | `test_evidence` |
| 3412 | Functional | Recover the concrete intersection patch and area responsible for a claimed penetration with rule-specific severity | `overlap_witness` | `test_evidence` |
| 3413 | Functional | Explain an unsupported classification by the exact exclusion reason for each candidate supporter | `support_refutation` | `test_evidence` |
| 3414 | Functional | Produce an ordered supporting witness for the native tall stack warning independent of input order | `stack_path` | `test_depth` |
| 3415 | Functional | Reconcile externally asserted rule, object and severity records with all verifier findings including omissions and multiplicity | `claim_sheet` | `test_evidence` |
| 3416 | Functional | Find a smallest subset of witnesses sufficient to drive the score below a specified threshold | `severity_budget` | `test_evidence` |
| 3417 | Functional | Identify which disabled constraint families would conceal infeasibility rather than merely suppress warnings | `rule_ablation` | `test_evidence` |
| 3418 | Functional | Compute minimum object review sets intersecting every direct pair or object-level hard defect | `repair_scope` | `test_evidence` |
| 3419 | Functional | Construct a smallest subset of existing scene objects retaining a selected violation and introducing no new rule identities | `witness_crop` | `test_evidence` |
| 3420 | Functional | Locate changes in a verdict caused solely by scene record ordering or irrelevant identifier spelling | `consistency_panel` | `test_evidence` |

## Review

[Implementation](../../src/sceneproof/review.py) · [Acceptance tests](../../tests/test_sceneproof_review.py)

| ID | Class | Requirement | Reference | Test |
| ---: | --- | --- | --- | --- |
| 3421 | Functional | Quantify how much local geometric neighborhood structure survives a second layout using tied rank sets | `neighbor_retention` | `test_layout` |
| 3422 | Functional | Recover the exact observer positions at which the angular order of two named object centers exchanges along a rail | `parallax_order` | `test_layout` |
| 3423 | Functional | Recognize an object that was relabelled as an exact non-overlapping tiling by multiple pieces in a second annotation | `split_evidence` | `test_layout` |
| 3424 | Functional | Find a minimum fixed-aspect comparison viewport containing named features in two stage annotations with guaranteed padding | `viewport_fit` | `test_layout` |
| 3425 | Functional | Find minimum geometric descriptor sets that uniquely identify all corresponding objects under view-specific ID changes | `identity_key` | `test_layout` |
| 3426 | Accessibility | Render a deterministic keyboard-readable stage map with explicit overlap cells and object legend | `stage_text` | `test_layout` |
| 3427 | Reliability | Read unambiguous bounded scene documents without silent duplicate member replacement or nonfinite JSON | `scene_document` | `test_read` |
| 3428 | Functional | Produce a machine-readable structural inspection with exact geometry, contact evidence, defects and advisory limits | `scene_packet` | `test_read` |
| 3429 | Usability | Present the consequences of a supplied scene pair in a self-contained local review with identity and score explanations | `compare_packet` | `test_read` |
| 3430 | Functional | Derive non-overlapping dimension line tracks from stage features for a compact scaled drawing | `stage_ruler` | `test_layout` |
