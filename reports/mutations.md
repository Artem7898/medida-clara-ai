# Targeted mutation testing / Pruebas de mutación dirigidas

Baseline passed / Pruebas iniciales superadas — 79

| Mutation / Mutación | Site / Ubicación | Result / Resultado | First failure / Primer fallo |
|---|---|---|---|
| `cm_scale` | app/domain.py:24 | Killed / Detectada | `test_order_does_not_pick_the_total` |
| `delta_sign` | app/domain.py:108 | Killed / Detectada | `test_order_does_not_pick_the_total` |
| `round_delta` | app/domain.py:108 | Killed / Detectada | `test_submillimetre_overrun_is_a_signed_mismatch` |
| `height_as_total` | app/domain.py:80 | Killed / Detectada | `test_other_dimensions_after_sections_do_not_change_the_sum` |
| `conflicts` | app/domain.py:81 | Killed / Detectada | `test_conflicting_totals_cannot_be_fixed_by_a_matching_sum` |
| `missing_unit` | app/domain.py:78 | Killed / Detectada | `test_count_of_people_and_missing_unit` |
| `short_list` | app/domain.py:99 | Killed / Detectada | `test_an_extra_dimension_cannot_complete_a_declared_list` |
| `unverified_list` | app/domain.py:101 | Killed / Detectada | `test_a_matching_sum_does_not_prove_completeness` |
| `sum_positions` | app/domain.py:97 | Killed / Detectada | `test_other_dimensions_after_sections_do_not_change_the_sum` |
| `ignore_value` | app/source.py:103 | Killed / Detectada | `test_each_claim_must_match_the_whole_mention` |
| `ignore_unit` | app/source.py:103 | Killed / Detectada | `test_each_claim_must_match_the_whole_mention` |
| `short_quote` | app/source.py:106 | Killed / Detectada | `test_each_claim_must_match_the_whole_mention` |
| `unmatched_claim` | app/source.py:112 | Killed / Detectada | `test_repeated_equal_measurements_need_distinct_mentions` |
| `omit_unitless` | app/source.py:118 | Killed / Detectada | `test_model_cannot_discard_a_bare_width` |
| `unchecked_claim` | app/source.py:92 | Killed / Detectada | `test_partial_beats_count_and_arithmetic` |
| `trust_model` | app/context.py:158 | Killed / Detectada | `test_order_does_not_pick_the_total` |
| `edge_as_section` | app/context.py:155 | Killed / Detectada | `test_skip_counts_and_recover_parallel_positions` |
| `partial_as_full` | app/partition.py:93 | Killed / Detectada | `test_partial_beats_count_and_arithmetic` |
| `assume_complete` | app/layout.py:117 | Killed / Detectada | `test_a_matching_sum_does_not_prove_completeness` |
| `uncertain_list` | app/layout.py:115 | Killed / Detectada | `test_a_matching_sum_does_not_prove_completeness` |
| `negative_list` | app/layout.py:114 | Killed / Detectada | `test_negative_claims_block_the_positive_substring` |
| `document_as_width` | app/layout.py:87 | Killed / Detectada | `test_document_numbers_do_not_drop_bare_measurements` |
| `question_as_fact` | app/grouping.py:57 | Killed / Detectada | `test_a_question_cannot_authorize_an_overhang` |
| `sum_excluded_side` | app/grouping.py:57 | Killed / Detectada | `test_inclusion_is_required_before_adding_an_overhang` |
| `split_doubt` | app/grouping.py:163 | Killed / Detectada | `test_ranged_positions_and_a_doubt_shared_by_two_measurements` |
| `ignore_part_width` | app/grouping.py:82 | Killed / Detectada | `test_individual_width_qualifies_a_section` |
| `count_already_met` | app/splits.py:23 | Killed / Detectada | `test_contradictory_or_additional_parts_block_the_sum` |
| `pending_not_required` | app/splits.py:30 | Killed / Detectada | `test_partial_survey_or_conflicting_design_is_not_a_known_split` |
| `ignore_count_doubt` | app/splits.py:31 | Killed / Detectada | `test_uncertain_count_or_partial_survey_does_not_prove_a_split` |
| `different_plan` | app/splits.py:29 | Killed / Detectada | `test_partial_survey_or_conflicting_design_is_not_a_known_split` |
| `pending_as_partial` | app/splits.py:34 | Killed / Detectada | `test_known_split_is_distinct_from_having_every_length` |
| `ignore_list_intro` | app/splits.py:51 | Killed / Detectada | `test_coverage_verb_opens_a_list_with_postposed_sizes` |
| `ignore_size_label` | app/splits.py:53 | Killed / Detectada | `test_linked_sizes_resolve_an_unfounded_reference_label` |
| `trust_declared_evidence` | app/source.py:92 | Killed / Detectada | `test_known_split_is_distinct_from_having_every_length` |

Killed / Detectadas 34 · Survived / Sobrevivientes 0 · Invalid / Inválidas 0 · Timeouts / Tiempos agotados 0

Score on valid mutations / Puntuación sobre mutaciones válidas — 34/34 (100.0%)
