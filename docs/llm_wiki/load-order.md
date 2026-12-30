# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->
1. [esbuild.config](modules/esbuild.config.md)
2. [llm-wiki_main](modules/llm-wiki_main.md)
3. [src_main](modules/src_main.md)
4. [provider](modules/provider.md)
5. [bind](modules/bind.md)
6. [deliver](modules/deliver.md)
7. [llm_wiki_cli___init__](modules/llm_wiki_cli___init__.md)
8. [api_types](modules/api_types.md)
9. [detectors](modules/detectors.md)
10. [styles](modules/styles.md)
11. [extractors___init__](modules/extractors___init__.md)
12. [fastapi_contracts](modules/fastapi_contracts.md)
13. [python_bindings](modules/python_bindings.md)
14. [bootstrap_service](modules/bootstrap_service.md)
15. [calibration___init__](modules/calibration___init__.md)
16. [dockerfile_parser](modules/dockerfile_parser.md)
17. [extractor_registry](modules/extractor_registry.md)
18. [go_calls](modules/go_calls.md)
19. [publication_targets](modules/publication_targets.md)
20. [python_observations](modules/python_observations.md)
21. [python_stdlib](modules/python_stdlib.md)
22. [python_imports](modules/python_imports.md)
23. [python_contracts](modules/python_contracts.md)
24. [resource_diagnostics](modules/resource_diagnostics.md)
25. [sync_guards](modules/sync_guards.md)
26. [versioning](modules/versioning.md)
27. [bump_cmd](modules/bump_cmd.md)
28. [release_cmd](modules/release_cmd.md)
29. [wiki_scaffold](modules/wiki_scaffold.md)
30. [yaml_syntax](modules/yaml_syntax.md)
31. [yaml_formats](modules/yaml_formats.md)
32. [llm_wiki_engine___init__](modules/llm_wiki_engine___init__.md)
33. [analysis_compatibility](modules/analysis_compatibility.md)
34. [health_policy](modules/health_policy.md)
35. [canonical_json](modules/canonical_json.md)
36. [python_implementation](modules/python_implementation.md)
37. [llm_wiki_engine_contracts](modules/llm_wiki_engine_contracts.md)
38. [context_knowledge_contract](modules/context_knowledge_contract.md)
39. [engine_events](modules/engine_events.md)
40. [filesystem_guard](modules/filesystem_guard.md)
41. [freshness_wording](modules/freshness_wording.md)
42. [health_summary](modules/health_summary.md)
43. [host](modules/host.md)
44. [extraction_jobs](modules/extraction_jobs.md)
45. [wiki_git_policy](modules/wiki_git_policy.md)
46. [immutable](modules/immutable.md)
47. [analysis_capture](modules/analysis_capture.md)
48. [flow_overview](modules/flow_overview.md)
49. [helper_runtime](modules/helper_runtime.md)
50. [python_calls](modules/python_calls.md)
51. [implementation_summary](modules/implementation_summary.md)
52. [integrations](modules/integrations.md)
53. [knowledge_validators](modules/knowledge_validators.md)
54. [layout](modules/layout.md)
55. [analysis_targets](modules/analysis_targets.md)
56. [current_contracts](modules/current_contracts.md)
57. [circuit_breaker](modules/circuit_breaker.md)
58. [knowledge_storage](modules/knowledge_storage.md)
59. [knowledge_audit](modules/knowledge_audit.md)
60. [lockfile](modules/lockfile.md)
61. [maintenance_status_format](modules/maintenance_status_format.md)
62. [maintenance_queue_format](modules/maintenance_queue_format.md)
63. [normalization_diagnostics](modules/normalization_diagnostics.md)
64. [packet_field_policy](modules/packet_field_policy.md)
65. [paths](modules/paths.md)
66. [progress](modules/progress.md)
67. [knowledge_packs](modules/knowledge_packs.md)
68. [query_result_format](modules/query_result_format.md)
69. [redaction](modules/redaction.md)
70. [request_json](modules/request_json.md)
71. [maintenance_cmd](modules/maintenance_cmd.md)
72. [large_draft_policy](modules/large_draft_policy.md)
73. [runtime_output](modules/runtime_output.md)
74. [search_rank](modules/search_rank.md)
75. [secure_file](modules/secure_file.md)
76. [storage_receipts](modules/storage_receipts.md)
77. [storage_sort](modules/storage_sort.md)
78. [storage_spool](modules/storage_spool.md)
79. [sync_ownership](modules/sync_ownership.md)
80. [task_compact_readable](modules/task_compact_readable.md)
81. [token_counters](modules/token_counters.md)
82. [token_counting](modules/token_counting.md)
83. [validation](modules/validation.md)
84. [planner](modules/planner.md)
85. [eval_lite___init__](modules/eval_lite___init__.md)
86. [broker](modules/broker.md)
87. [host_broker](modules/host_broker.md)
88. [data_flow](modules/data_flow.md)
89. [documentation_model_policy](modules/documentation_model_policy.md)
90. [documentation_review](modules/documentation_review.md)
91. [drift_report](modules/drift_report.md)
92. [publication_links](modules/publication_links.md)
93. [extract_format](modules/extract_format.md)
94. [knowledge_evidence](modules/knowledge_evidence.md)
95. [implementation_evidence](modules/implementation_evidence.md)
96. [reference_providers](modules/reference_providers.md)
97. [infrastructure_state](modules/infrastructure_state.md)
98. [io](modules/io.md)
99. [query_cmd](modules/query_cmd.md)
100. [task_cmd](modules/task_cmd.md)
101. [services_schema](modules/services_schema.md)
102. [skills](modules/skills.md)
103. [instruction_ownership](modules/instruction_ownership.md)
104. [rendering_lifecycle](modules/rendering_lifecycle.md)
105. [knowledge_reuse_format](modules/knowledge_reuse_format.md)
106. [knowledge_reuse](modules/knowledge_reuse.md)
107. [knowledge_storage_io](modules/knowledge_storage_io.md)
108. [reference_cmd](modules/reference_cmd.md)
109. [cli_reference](modules/cli_reference.md)
110. [inventory_trust](modules/inventory_trust.md)
111. [sync_analysis_storage](modules/sync_analysis_storage.md)
112. [typescript_helper_identity](modules/typescript_helper_identity.md)
113. [maintenance_protocol](modules/maintenance_protocol.md)
114. [maintenance_recovery](modules/maintenance_recovery.md)
115. [maintenance_shapes](modules/maintenance_shapes.md)
116. [maintenance_state](modules/maintenance_state.md)
117. [maintenance_projection](modules/maintenance_projection.md)
118. [path_policy](modules/path_policy.md)
119. [lint_request](modules/lint_request.md)
120. [migrate_service](modules/migrate_service.md)
121. [packages](modules/packages.md)
122. [sync_service](modules/sync_service.md)
123. [upgrade_service](modules/upgrade_service.md)
124. [gitignore](modules/gitignore.md)
125. [config](modules/config.md)
126. [mcp_cmd](modules/mcp_cmd.md)
127. [search_cmd](modules/search_cmd.md)
128. [skills_cmd](modules/skills_cmd.md)
129. [common](modules/common.md)
130. [native_diagnostics](modules/native_diagnostics.md)
131. [imports](modules/imports.md)
132. [python_extractor](modules/python_extractor.md)
133. [legacy_hooks](modules/legacy_hooks.md)
134. [hook_cmd](modules/hook_cmd.md)
135. [plugins](modules/plugins.md)
136. [install_cmd](modules/install_cmd.md)
137. [diagrams](modules/diagrams.md)
138. [plugin_samples](modules/plugin_samples.md)
139. [plugins_cmd](modules/plugins_cmd.md)
140. [relationships](modules/relationships.md)
141. [team](modules/team.md)
142. [protected_artifacts](modules/protected_artifacts.md)
143. [source_selection](modules/source_selection.md)
144. [documentation_policy](modules/documentation_policy.md)
145. [sync_manifest](modules/sync_manifest.md)
146. [unfinished_merges](modules/unfinished_merges.md)
147. [manifest_storage](modules/manifest_storage.md)
148. [wiki_media](modules/wiki_media.md)
149. [site_html_check](modules/site_html_check.md)
150. [markdown_sections](modules/markdown_sections.md)
151. [search_lexical](modules/search_lexical.md)
152. [sync_transition_execution](modules/sync_transition_execution.md)
153. [wiki_surface](modules/wiki_surface.md)
154. [wiki_lifecycle](modules/wiki_lifecycle.md)
155. [upgrade_runtime](modules/upgrade_runtime.md)
156. [concept_identity](modules/concept_identity.md)
157. [publication_config](modules/publication_config.md)
158. [observe](modules/observe.md)
159. [ci_installer](modules/ci_installer.md)
160. [install_ci_cmd](modules/install_ci_cmd.md)
161. [uninstall_cmd](modules/uninstall_cmd.md)
162. [publication_contracts](modules/publication_contracts.md)
163. [publication_references](modules/publication_references.md)
164. [knowledge_graph](modules/knowledge_graph.md)
165. [knowledge_model](modules/knowledge_model.md)
166. [context_request_format](modules/context_request_format.md)
167. [knowledge_envelope](modules/knowledge_envelope.md)
168. [task_implementation](modules/task_implementation.md)
169. [knowledge_freshness](modules/knowledge_freshness.md)
170. [health_contract](modules/health_contract.md)
171. [knowledge_governance](modules/knowledge_governance.md)
172. [governed_names](modules/governed_names.md)
173. [knowledge_kinds](modules/knowledge_kinds.md)
174. [knowledge_links](modules/knowledge_links.md)
175. [knowledge_storage_access](modules/knowledge_storage_access.md)
176. [knowledge_stream_audit](modules/knowledge_stream_audit.md)
177. [pack_interfaces](modules/pack_interfaces.md)
178. [domain_pack](modules/domain_pack.md)
179. [source_snapshot](modules/source_snapshot.md)
180. [api_contracts](modules/api_contracts.md)
181. [api_diff](modules/api_diff.md)
182. [api_diff_cmd](modules/api_diff_cmd.md)
183. [dependency_versions](modules/dependency_versions.md)
184. [services_dependencies](modules/services_dependencies.md)
185. [entrypoints](modules/entrypoints.md)
186. [drift_evidence](modules/drift_evidence.md)
187. [drift_facts](modules/drift_facts.md)
188. [infrastructure_inventory](modules/infrastructure_inventory.md)
189. [infrastructure_sync](modules/infrastructure_sync.md)
190. [canonical_pages](modules/canonical_pages.md)
191. [inventory_cache](modules/inventory_cache.md)
192. [extractor_helpers](modules/extractor_helpers.md)
193. [go_extractor](modules/go_extractor.md)
194. [haskell_extractor](modules/haskell_extractor.md)
195. [rust_extractor](modules/rust_extractor.md)
196. [ts_extractor](modules/ts_extractor.md)
197. [capability_diagnostics](modules/capability_diagnostics.md)
198. [extraction_service](modules/extraction_service.md)
199. [team_cmd](modules/team_cmd.md)
200. [drift_admission](modules/drift_admission.md)
201. [helper_cache](modules/helper_cache.md)
202. [helper_preparation](modules/helper_preparation.md)
203. [init_cmd](modules/init_cmd.md)
204. [prepare_extractors_cmd](modules/prepare_extractors_cmd.md)
205. [module_coverage](modules/module_coverage.md)
206. [module_maps](modules/module_maps.md)
207. [source_path_diagnostics](modules/source_path_diagnostics.md)
208. [sync_analysis_cache](modules/sync_analysis_cache.md)
209. [storage_usage](modules/storage_usage.md)
210. [query_request_format](modules/query_request_format.md)
211. [search_service](modules/search_service.md)
212. [section_ownership](modules/section_ownership.md)
213. [drift_comparison](modules/drift_comparison.md)
214. [merge_conflicts](modules/merge_conflicts.md)
215. [maintenance_evidence](modules/maintenance_evidence.md)
216. [maintenance_status](modules/maintenance_status.md)
217. [search_discovery](modules/search_discovery.md)
218. [source_metadata](modules/source_metadata.md)
219. [context_packet](modules/context_packet.md)
220. [context_response_format](modules/context_response_format.md)
221. [context_budget_format](modules/context_budget_format.md)
222. [source_retirement](modules/source_retirement.md)
223. [page_custody](modules/page_custody.md)
224. [historical_sources](modules/historical_sources.md)
225. [historical_retirement](modules/historical_retirement.md)
226. [module_retirement](modules/module_retirement.md)
227. [sync_retained_links](modules/sync_retained_links.md)
228. [workflow_migration](modules/workflow_migration.md)
229. [verification_contracts](modules/verification_contracts.md)
230. [wiki_operations](modules/wiki_operations.md)
231. [engine](modules/engine.md)
232. [wiki_surface_index](modules/wiki_surface_index.md)
233. [calibration_contracts](modules/calibration_contracts.md)
234. [documentation_worklist](modules/documentation_worklist.md)
235. [knowledge_index](modules/knowledge_index.md)
236. [knowledge_artifacts](modules/knowledge_artifacts.md)
237. [knowledge_generation](modules/knowledge_generation.md)
238. [knowledge_orchestration](modules/knowledge_orchestration.md)
239. [bootstrap_runtime](modules/bootstrap_runtime.md)
240. [change_selection](modules/change_selection.md)
241. [described_pages](modules/described_pages.md)
242. [drift_snapshots](modules/drift_snapshots.md)
243. [drift_dependencies](modules/drift_dependencies.md)
244. [drift_effects](modules/drift_effects.md)
245. [drift_openapi](modules/drift_openapi.md)
246. [drift_owners](modules/drift_owners.md)
247. [drift_python](modules/drift_python.md)
248. [drift_reachability](modules/drift_reachability.md)
249. [drift_dependents](modules/drift_dependents.md)
250. [drift_traversal](modules/drift_traversal.md)
251. [historical_release](modules/historical_release.md)
252. [knowledge_maintenance](modules/knowledge_maintenance.md)
253. [review_service](modules/review_service.md)
254. [review_cmd](modules/review_cmd.md)
255. [impact](modules/impact.md)
256. [drift_render](modules/drift_render.md)
257. [scoped_sync_repair](modules/scoped_sync_repair.md)
258. [sync_analysis](modules/sync_analysis.md)
259. [sync_transitions](modules/sync_transitions.md)
260. [sync_generated_sections](modules/sync_generated_sections.md)
261. [sync_runtime](modules/sync_runtime.md)
262. [knowledge_loader](modules/knowledge_loader.md)
263. [migrate_runtime](modules/migrate_runtime.md)
264. [knowledge_consumption](modules/knowledge_consumption.md)
265. [documentation_native](modules/documentation_native.md)
266. [wiki-candidate_prepare](modules/wiki-candidate_prepare.md)
267. [evidence_diagnostics](modules/evidence_diagnostics.md)
268. [health_details](modules/health_details.md)
269. [knowledge_coverage](modules/knowledge_coverage.md)
270. [knowledge_observability](modules/knowledge_observability.md)
271. [knowledge_cmd](modules/knowledge_cmd.md)
272. [status_cmd](modules/status_cmd.md)
273. [documentation_queries](modules/documentation_queries.md)
274. [documentation_claim_evidence](modules/documentation_claim_evidence.md)
275. [documentation_wiki_input](modules/documentation_wiki_input.md)
276. [drift_lookups](modules/drift_lookups.md)
277. [drift_section_budget](modules/drift_section_budget.md)
278. [drift_sections](modules/drift_sections.md)
279. [drift_history](modules/drift_history.md)
280. [drift_views](modules/drift_views.md)
281. [drift_mapping](modules/drift_mapping.md)
282. [drift_projection](modules/drift_projection.md)
283. [drift_view_projection](modules/drift_view_projection.md)
284. [drift_content](modules/drift_content.md)
285. [evidence_explanation](modules/evidence_explanation.md)
286. [flow_followup](modules/flow_followup.md)
287. [flow_inspection](modules/flow_inspection.md)
288. [knowledge_projection](modules/knowledge_projection.md)
289. [metrics](modules/metrics.md)
290. [metrics_cmd](modules/metrics_cmd.md)
291. [site_export](modules/site_export.md)
292. [sync_range](modules/sync_range.md)
293. [knowledge_storage_lifecycle](modules/knowledge_storage_lifecycle.md)
294. [publication_snapshot](modules/publication_snapshot.md)
295. [publication_impact](modules/publication_impact.md)
296. [publication_cmd](modules/publication_cmd.md)
297. [publication_candidate_cmd](modules/publication_candidate_cmd.md)
298. [drift_ownership](modules/drift_ownership.md)
299. [drift_check](modules/drift_check.md)
300. [drift_action](modules/drift_action.md)
301. [large_draft_preview](modules/large_draft_preview.md)
302. [publication_candidate](modules/publication_candidate.md)
303. [checkout](modules/checkout.md)
304. [run](modules/run.md)
305. [publication_delivery](modules/publication_delivery.md)
306. [git_transport](modules/git_transport.md)
307. [publish](modules/publish.md)
308. [knowledge_storage_diagnostics](modules/knowledge_storage_diagnostics.md)
309. [knowledge_storage_cmd](modules/knowledge_storage_cmd.md)
310. [wiki_commits](modules/wiki_commits.md)
311. [merged_pages](modules/merged_pages.md)
312. [merged_surfaces](modules/merged_surfaces.md)
313. [unrecorded_pages](modules/unrecorded_pages.md)
314. [wiki_git_delivery](modules/wiki_git_delivery.md)
315. [wiki_merge](modules/wiki_merge.md)
316. [knowledge_verification](modules/knowledge_verification.md)
317. [documentation_query_builder](modules/documentation_query_builder.md)
318. [generate_prompt_cmd](modules/generate_prompt_cmd.md)
319. [context_service](modules/context_service.md)
320. [context_packet_builder](modules/context_packet_builder.md)
321. [context_budget](modules/context_budget.md)
322. [context_metadata_export](modules/context_metadata_export.md)
323. [documentation_run_dependencies](modules/documentation_run_dependencies.md)
324. [documentation_run_contracts](modules/documentation_run_contracts.md)
325. [documentation_run_schema](modules/documentation_run_schema.md)
326. [workspace](modules/workspace.md)
327. [integrity](modules/integrity.md)
328. [packet](modules/packet.md)
329. [publication](modules/publication.md)
330. [refresh](modules/refresh.md)
331. [documentation_run_prepare](modules/documentation_run_prepare.md)
332. [record](modules/record.md)
333. [verify](modules/verify.md)
334. [export](modules/export.md)
335. [documentation_run___init__](modules/documentation_run___init__.md)
336. [docs_cmd](modules/docs_cmd.md)
337. [controller](modules/controller.md)
338. [lint_service](modules/lint_service.md)
339. [doctor_service](modules/doctor_service.md)
340. [doctor_cmd](modules/doctor_cmd.md)
341. [ci_report](modules/ci_report.md)
342. [render_summary](modules/render_summary.md)
343. [ci_check_cmd](modules/ci_check_cmd.md)
344. [maintenance_queue](modules/maintenance_queue.md)
345. [cli_declarations](modules/cli_declarations.md)
346. [queue_cmd](modules/queue_cmd.md)
347. [site_cmd](modules/site_cmd.md)
348. [trigger_cmd](modules/trigger_cmd.md)
349. [commands___init__](modules/commands___init__.md)
350. [native_inspection](modules/native_inspection.md)
351. [obsidian](modules/obsidian.md)
352. [obsidian_cmd](modules/obsidian_cmd.md)
353. [cli](modules/cli.md)
354. [publication_maintenance](modules/publication_maintenance.md)
355. [search_source](modules/search_source.md)
356. [search_discovery_capture](modules/search_discovery_capture.md)
357. [surface_index_format](modules/surface_index_format.md)
358. [engine___init__](modules/engine___init__.md)
359. [wiki_write_basis](modules/wiki_write_basis.md)
360. [bootstrap_recovery](modules/bootstrap_recovery.md)
361. [maintenance_service](modules/maintenance_service.md)
362. [sync_recovery](modules/sync_recovery.md)
363. [workflow_profile](modules/workflow_profile.md)
364. [task_evidence](modules/task_evidence.md)
365. [task_contract](modules/task_contract.md)
366. [task_context](modules/task_context.md)
367. [task_compact](modules/task_compact.md)
368. [behavior_reference](modules/behavior_reference.md)
369. [context_session](modules/context_session.md)
370. [api](modules/api.md)
371. [mcp_server](modules/mcp_server.md)
372. [task_compact_delivery](modules/task_compact_delivery.md)
373. [task_context_v2](modules/task_context_v2.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [render_summary](modules/render_summary.md) | `FRESHNESS_STATES = frozenset`, `AVAILABILITY_STATES = frozenset`, `SNAPSHOT_STATES = frozenset`, `GOVERNANCE_STATES = frozenset`, `GOVERNANCE_LEDGER_STATES = frozenset`, `GOVERNANCE_PROJECTION_STATES = frozenset`, `DRIFT_STATES = frozenset`, `VERIFICATION_STATES = frozenset`, `RECORDED_RESULTS = frozenset`, `REPORT_FIELDS = frozenset`, `AVAILABILITY_FIELDS = frozenset`, `FRESHNESS_FIELDS = frozenset`, `SNAPSHOT_FIELDS = frozenset`, `GOVERNANCE_FIELDS = frozenset`, `DRIFT_FIELDS = frozenset`, `VERIFICATION_FIELDS = frozenset` |
| [llm-wiki_main](modules/llm-wiki_main.md) | `__export`, `module.exports = __toCommonJS`, `import_obsidian = require`, `import_child_process = require` |
| [git_transport](modules/git_transport.md) | `_OID = re.compile` |
| [publish](modules/publish.md) | `sys.path.insert`, `sys.path.insert`, `checkout = importlib.import_module`, `git_transport = importlib.import_module` |
| [provider](modules/provider.md) | `FULL_SHA = re.compile` |
| [observe](modules/observe.md) | `sys.path.insert`, `git = importlib.import_module`, `sys.path.insert`, `checkout = importlib.import_module` |
| [llm_wiki_cli___init__](modules/llm_wiki_cli___init__.md) | `_provide_knowledge_core_integrations` |
| [api](modules/api.md) | `_CALIBRATION_CONTROLLER_TYPE_EXPORTS = frozenset`, `_CALIBRATION_HOST_TYPE_EXPORTS = frozenset`, `_CALIBRATION_CONTROLLER_MODULES = frozenset`, `_CALIBRATION_HOST_MODULES = frozenset`, `_WIKI_INPUT_ARTIFACT_CATEGORIES = frozenset`, `_WIKI_INPUT_WORKSPACE_CATEGORIES = frozenset`, `_P = ParamSpec`, `_R = TypeVar`, `setattr`, `_NATIVE_QUERY_ERROR_FIELDS = frozenset`, `_QUALIFIED_GRAPH_KIND_RE = re.compile`, `install_documentation_ci_workflow = _api_boundary`, `prepare_publication_maintenance = _api_boundary`, `build_publication_patch = _api_boundary`, `adopt_documentation_wiki_snapshot = _api_boundary`, `fingerprint_documentation_wiki_input = _api_boundary`, `prepare_documentation_run = _api_boundary`, `get_documentation_run_status = _api_boundary`, `build_documentation_agent_packet = _api_boundary`, `record_documentation_agent_result = _api_boundary`, `verify_documentation_run = _api_boundary`, `select_documentation_model = _api_boundary`, `validate_documentation_model_selection = _api_boundary`, `setattr`, `prepare_p0_calibration_run = _deprecated_api_alias`, `admit_p0_calibration_run = _deprecated_api_alias`, `get_p0_calibration_run_status = _deprecated_api_alias`, `build_p0_calibration_agent_packet = _deprecated_api_alias`, `dispatch_p0_calibration_agent = _deprecated_api_alias`, `record_p0_calibration_agent_result = _deprecated_api_alias`, `verify_p0_calibration_run = _deprecated_api_alias`, `use_p0_calibration_host_broker_authenticator = _deprecated_api_alias` |
| [cli_declarations](modules/cli_declarations.md) | `SITE_FORMAT_CHOICES = sorted`, `SITE_PROFILE_CHOICES = sorted`, `LINK_MODE_CHOICES = sorted`, `KNOWLEDGE_METADATA_CHOICES = sorted`, `KNOWLEDGE_PROFILE_CHOICES = sorted`, `KNOWLEDGE_MODE_CHOICES = tuple` |
| [knowledge_cmd](modules/knowledge_cmd.md) | `_RECOVERABLE_PROJECTION_CODES = frozenset` |
| [mcp_cmd](modules/mcp_cmd.md) | `_MCP_SERVICE_EXPORTS = frozenset`, `_MISSING = object` |
| [release_cmd](modules/release_cmd.md) | `_UNRELEASED_RE = re.compile`, `_REF_LINK_RE = re.compile`, `_GITHUB_REPO_RE = re.compile`, `_UNRELEASED_BODY_RE = re.compile` |
| [trigger_cmd](modules/trigger_cmd.md) | `GIT_DIR = Path` |
| [config](modules/config.md) | `_CONFIG_EXPECTATION_UNSET = object`, `_RENDER_STATE_FIELDS = frozenset`, `_PENDING_CLEANUP_FIELDS = frozenset`, `_RENDER_PROFILES = frozenset`, `_RENDER_REASONS = frozenset`, `_OPAQUE_CONFIG_REASONS = frozenset` |
| [engine___init__](modules/engine___init__.md) | `_P = ParamSpec`, `_R = TypeVar` |
| [planner](modules/planner.md) | `_CONTENT_ADDRESS_RE = re.compile`, `_CAPABILITY_RE = re.compile`, `_MISSING = object`, `_TASK_FIELDS = frozenset`, `_ORACLE_FIELDS = frozenset` |
| [common](modules/common.md) | `_HASH_TOKEN_SPLIT_RE = re.compile`, `INCLUDE_TEST_LANGUAGES = frozenset`, `NON_IMPORT_TIME_SCOPES = frozenset`, `_BUNDLED_HELPER_IMPLEMENTATIONS = frozenset`, `_WINDOWS_BUNDLED_HELPER_IMPLEMENTATIONS = frozenset`, `BUNDLED_HELPER_IMPLEMENTATION_PATHS = frozenset` |
| [python_bindings](modules/python_bindings.md) | `BUILTIN_NAMES = frozenset`, `_NAMESPACE_MUTATORS = frozenset`, `_DISPATCH_SLOTS = frozenset` |
| [python_extractor](modules/python_extractor.md) | `_DEPRECATION_CATEGORIES = frozenset`, `_TYPE_CHECKING_MODULES = frozenset` |
| [analysis_capture](modules/analysis_capture.md) | `_ISSUER = object`, `_CAPTURE = ContextVar`, `REGISTRY_PATH = Path(__file__).with_name` |
| [api_contracts](modules/api_contracts.md) | `_STATUS_REF_RE = re.compile`, `_PATH_PARAMETER_RE = re.compile`, `_SAFE_ID_RE = re.compile`, `_NONE_ANNOTATION_RE = re.compile`, `_UNKNOWN = object` |
| [bootstrap_runtime](modules/bootstrap_runtime.md) | `_SOURCE_DOC_LINK_RE = re.compile`, `_OPEN_LINK_RE = re.compile`, `GENERATED_NOTES = frozenset`, `_FLOWCHART_NODE_LINE = re.compile`, `_EMPTY_MAPPING = MappingProxyType` |
| [broker](modules/broker.md) | `SUPPORTED_OCI_RUNTIMES = frozenset`, `SUPPORTED_AGENT_ROLES = frozenset`, `_SLUG_RE = re.compile`, `_IDEMPOTENCY_RE = re.compile`, `_PUBLIC_RECIPIENT_RE = re.compile`, `_CONTAINER_NAME_RE = re.compile`, `_IMAGE_RE = re.compile`, `_NUMERIC_USER_RE = re.compile`, `_HEX_32_RE = re.compile`, `_CONTROL_RE = re.compile`, `_RECEIPT_STATUSES = frozenset`, `_CLEANUP_STATUSES = frozenset`, `_restore_legacy_definition_modules` |
| [calibration_contracts](modules/calibration_contracts.md) | `_CALIBRATION_PRIORITIES = frozenset`, `_SOURCE_PROVENANCE = frozenset`, `_CONFIDENCE_VALUES = frozenset`, `_MUTATION_HTTP_METHODS = frozenset`, `_restore_legacy_definition_modules` |
| [controller](modules/controller.md) | `CALIBRATION_TERMINAL_STATES = frozenset`, `ADMISSION_PROFILES = frozenset`, `_PORTABLE_ID_RE = re.compile`, `_EXTERNAL_DISPATCH_FAILURE_REASONS = frozenset`, `_DOCUMENT_SUFFIXES = frozenset`, `_ROOT_DOCUMENT_NAMES = frozenset`, `_PROJECT_MANIFEST_NAMES = frozenset`, `_ALLOWED_ROOT_FILES = frozenset`, `_ALLOWED_ROOT_DIRS = frozenset`, `_FILE_URI_RE = re.compile`, `_WINDOWS_ABSOLUTE_PATH_RE = re.compile`, `_POSIX_ABSOLUTE_PATH_RE = re.compile`, `admit_p0_calibration_run = _deprecated_calibration_alias`, `build_p0_calibration_agent_packet = _deprecated_calibration_alias`, `dispatch_p0_calibration_agent = _deprecated_calibration_alias`, `get_p0_calibration_run_status = _deprecated_calibration_alias`, `prepare_p0_calibration_run = _deprecated_calibration_alias`, `record_p0_calibration_agent_result = _deprecated_calibration_alias`, `verify_p0_calibration_run = _deprecated_calibration_alias`, `_restore_legacy_definition_modules` |
| [host_broker](modules/host_broker.md) | `_HOST_BROKER_AUTHENTICATOR = ContextVar`, `use_p0_calibration_host_broker_authenticator.__name__ = 'use_p0_calibration_host_broker_authenticator'`, `use_p0_calibration_host_broker_authenticator.__qualname__ = 'use_p0_calibration_host_broker_authenticator'`, `_restore_legacy_definition_modules` |
| [change_selection](modules/change_selection.md) | `_COMMIT_ENDPOINT = re.compile`, `_GIT_OID = re.compile`, `_DIFF_HEADER = re.compile`, `_AMBIGUOUS_REF_WARNING = re.compile`, `_HFS_IGNORABLE = str.maketrans` |
| [ci_installer](modules/ci_installer.md) | `MANAGED_WORKFLOW_PATH = Path`, `DOCUMENTATION_WORKFLOW_PATH = Path`, `DRIFT_WORKFLOW_PATH = Path`, `_ACTION_REF_RE = re.compile`, `_MANAGED_HEADER_RE = re.compile` |
| [ci_report](modules/ci_report.md) | `_CI_REQUIRED_FIELDS = frozenset`, `_CI_OPTIONAL_FIELDS = frozenset`, `_KNOWLEDGE_SUMMARY_FIELDS = frozenset`, `_LINT_ISSUE_REQUIRED_FIELDS = frozenset`, `_LINT_ISSUE_OPTIONAL_FIELDS = frozenset`, `_EXTRACTOR_JOB_FIELDS = frozenset`, `_DOCTOR_FIELDS = frozenset`, `_AVAILABILITY_FIELDS = frozenset`, `_FRESHNESS_FIELDS = frozenset`, `_SNAPSHOT_FIELDS = frozenset`, `_GOVERNANCE_FIELDS = frozenset`, `_DRIFT_FIELDS = frozenset`, `_VERIFICATION_FIELDS = frozenset`, `_FRESHNESS_STATES = frozenset`, `_AVAILABILITY_STATES = frozenset`, `_SNAPSHOT_STATES = frozenset`, `_GOVERNANCE_STATES = frozenset`, `_GOVERNANCE_LEDGER_STATES = frozenset`, `_GOVERNANCE_PROJECTION_STATES = frozenset`, `_DRIFT_STATES = frozenset`, `_VERIFICATION_STATES = frozenset`, `_RECORDED_RESULTS = frozenset`, `_JSON_EVIDENCE_STATES = frozenset`, `_REASON_RE = re.compile` |
| [cli_reference](modules/cli_reference.md) | `_MODULE = re.compile`, `_QUALNAME = re.compile` |
| [context_packet_builder](modules/context_packet_builder.md) | `_RECONCILIATION_FACETS = frozenset`, `_RECONCILIATION_FACET_FIELDS = frozenset`, `_CAPTURE_GUARDS = ContextVar` |
| [data_flow](modules/data_flow.md) | `_COMMON_STATIC_CALLS = frozenset` |
| [services_dependencies](modules/services_dependencies.md) | `_DEPENDENCY_MODULE_LANGUAGES = frozenset`, `_WIRING_NAMES = frozenset`, `_PYTHON_MANIFEST_EXCLUDED_DIRS = frozenset`, `_NODE_BUILTINS = frozenset`, `_TS_MANIFEST_EXCLUDED_DIRS = frozenset`, `_GO_MANIFEST_EXCLUDED_DIRS = frozenset`, `_RUST_INTERNAL_ROOTS = frozenset`, `_HASKELL_MANIFEST_EXCLUDED_DIRS = frozenset`, `_CABAL_FIELD_RE = re.compile`, `_CABAL_STANZA_RE = re.compile`, `_STACK_FIELD_RE = re.compile`, `_NIX_HASKELL_PACKAGE_SKIP_NAMES = frozenset`, `_REQUIREMENTS_PIN_RE = re.compile` |
| [dependency_versions](modules/dependency_versions.md) | `_EXCLUDED_DIRS = frozenset`, `_SOURCE_NAMES = frozenset`, `_PYTHON_NAME_RE = re.compile` |
| [described_pages](modules/described_pages.md) | `_LOCATION = re.compile`, `_PATH = re.compile` |
| [diagrams](modules/diagrams.md) | `_CLASS_SAFE = re.compile`, `_COLOR_SAFE = re.compile` |
| [doctor_service](modules/doctor_service.md) | `_REASON_RE = re.compile`, `_FRESHNESS_STATES = tuple`, `_CONFIRMED_STALE_STATES = frozenset`, `_INDETERMINATE_STATES = frozenset`, `_VERIFICATION_UNHEALTHY_STATES = frozenset` |
| [documentation_claim_evidence](modules/documentation_claim_evidence.md) | `_CLAIM_FIELDS = frozenset`, `_CLAIM_REQUIRED = frozenset`, `_CAPTURE_FIELDS = frozenset`, `_CAPTURE_REQUIRED = frozenset`, `_RESOLUTIONS = frozenset`, `_EVIDENCE_STATES = frozenset`, `_FRESHNESS_STATES = frozenset`, `_EVALUATED_FRESHNESS_DISCLOSURE_RE = re.compile`, `_AVAILABILITY_STATES = frozenset`, `_OWNERSHIP_STATES = frozenset`, `_CAPTURE_STATES = frozenset`, `_REDACTION_STATES = frozenset`, `_ENVIRONMENT_MODES = frozenset`, `_RUNTIME_CAPTURE_SUFFIXES = frozenset`, `_UNINSPECTED_MEDIA_SUFFIXES = frozenset`, `_UNINSPECTED_MEDIA_LIMITATIONS = frozenset`, `_SAFE_ID_RE = re.compile`, `_MACHINE_REASON_RE = re.compile`, `_WINDOWS_DRIVE_RE = re.compile`, `_CREDENTIAL_VALUE_RE = re.compile`, `_MACHINE_ABSOLUTE_PATH_RE = re.compile` |
| [documentation_model_policy](modules/documentation_model_policy.md) | `SUPPORTED_PROVIDER_FAMILIES = frozenset`, `SUPPORTED_MODEL_TIERS = frozenset`, `SUPPORTED_INVOCATION_MODES = frozenset`, `SUPPORTED_SELECTION_BASES = frozenset`, `_SLUG_RE = re.compile`, `_HEX_DIGEST_RE = re.compile`, `_CONTROL_RE = re.compile`, `_PUBLIC_IDENTIFIER_RE = re.compile`, `_CREDENTIAL_VALUE_RE = re.compile`, `_SENSITIVE_KEYS = frozenset` |
| [documentation_policy](modules/documentation_policy.md) | `AGENT_POLICY_FILENAMES = frozenset`, `SOURCE_BASELINE_EXCLUDED_DIRS = frozenset` |
| [documentation_queries](modules/documentation_queries.md) | `_QUALIFIED_NAME_RE = re.compile`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_CONTEXT_COVERAGE_LIMITATION_RE = re.compile`, `_QUERY_PRESENTATION_TEXT_FIELDS = frozenset`, `_KNOWLEDGE_SELECTION_REJECTING_FINDINGS = frozenset`, `_QueryParameters = ParamSpec` |
| [documentation_query_builder](modules/documentation_query_builder.md) | `_UNSET_DIFF_HEADER = object` |
| [documentation_review](modules/documentation_review.md) | `SUPPORTED_REVIEW_SOURCES = frozenset`, `SUPPORTED_FINDING_SEVERITIES = frozenset`, `SUPPORTED_FINDING_STATUSES = frozenset`, `TERMINAL_FINDING_STATUSES = frozenset`, `SUPPORTED_PACKET_ROLES = frozenset`, `SUPPORTED_LEDGER_STATES = frozenset`, `_CATEGORY_RE = re.compile`, `_FINDING_FIELDS = frozenset`, `_PACKET_FIELDS = frozenset`, `_RECONCILIATION_FIELDS = frozenset`, `_LEDGER_FIELDS = frozenset`, `_PACKET_COLLECTION_FIELDS = frozenset` |
| [documentation_run___init__](modules/documentation_run___init__.md) | `__annotations__ = dict`, `_conditional_annotations = getattr`, `__conditional_annotations__ = set`, `_MISSING = object`, `_HISTORICAL_CLASS_FIRSTLINENO = dict`, `_COMPATIBILITY_NAMES = tuple`, `_COMPATIBILITY_OWNERS = dict`, `_DELETED_COMPATIBILITY_OWNERS = dict`, `_sys.modules[__name__].__class__ = _CompatibilityModule` |
| [documentation_run_contracts](modules/documentation_run_contracts.md) | `SUPPORTED_RUN_STATES = frozenset`, `SUPPORTED_BASELINE_STRATEGIES = frozenset`, `SUPPORTED_AGENT_STAGES = frozenset`, `SUPPORTED_AGENT_RESULT_STATUSES = frozenset`, `_AGENT_RESULT_FIELDS = frozenset`, `_IMPORTED_PAGE_EDIT_FIELDS = frozenset`, `_AGENT_FINDING_FIELDS = frozenset`, `_AGENT_FINDING_STATUSES = frozenset`, `_AGENT_FINDING_SEVERITIES = frozenset`, `SUPPORTED_FRESHNESS_POLICIES = frozenset`, `_NATIVE_ARTIFACT_PATHS = frozenset`, `_PACKET_FORBIDDEN_FIELDS = frozenset`, `_PACKET_FORBIDDEN_KEY_SUFFIXES = frozenset` |
| [documentation_wiki_input](modules/documentation_wiki_input.md) | `SUPPORTED_MANIFEST_VERSIONS = frozenset`, `FRESHNESS_POLICIES = frozenset`, `_HASH_RE = re.compile`, `_OPENAPI_GENERATION_INPUT_FIELDS = frozenset`, `_SUPPORTED_GENERATION_INPUTS = frozenset`, `_GENERATED_MARKER_RE = re.compile`, `_WINDOWS_RESERVED_NAMES = frozenset`, `_WINDOWS_FORBIDDEN_CHARS = frozenset`, `_CANONICAL_ROOT_FILES = frozenset`, `_CANONICAL_MARKDOWN_DIRS = frozenset`, `_REJECTED_DIRECTORY_NAMES = frozenset`, `_REJECTED_FILE_NAMES = frozenset` |
| [documentation_worklist](modules/documentation_worklist.md) | `IMPORTED_PAGE_CLASSIFICATIONS = frozenset`, `GROUNDING_STATUSES = frozenset`, `WORK_ITEM_STATUSES = frozenset`, `_USER_PROFILE_DEFERRED_CATEGORIES = frozenset`, `_USER_PROFILE_INDEX_CATEGORIES = frozenset`, `_PRIMARY_FLOW_CATEGORIES = frozenset`, `_MARKDOWN_COMMENT_RE = re.compile`, `_MARKDOWN_LINK_RE = re.compile`, `_HEADING_RE = re.compile`, `_SOURCE_PATH_RE = re.compile` |
| [domain_pack](modules/domain_pack.md) | `CODE_DOCS_PACK = DomainPack` |
| [drift_admission](modules/drift_admission.md) | `_FILE_CAUSES = frozenset`, `_SKIPPING_HELPERS = frozenset`, `_SKIPPED_DIRECTORIES = frozenset` |
| [drift_dependencies](modules/drift_dependencies.md) | `_REQUIREMENT = re.compile`, `_SPECIFIER = re.compile`, `_MARKER_NAMES = frozenset`, `_MARKER_OPERATORS = frozenset`, `_MARKER_TOKEN = re.compile`, `_HASH_START = re.compile`, `_HASH = re.compile` |
| [drift_lookups](modules/drift_lookups.md) | `_FALLBACK_REASONS = frozenset` |
| [drift_openapi](modules/drift_openapi.md) | `_VERSION = re.compile`, `_SLOT = re.compile`, `_UNSAFE_TOKEN = re.compile`, `_FIELD_SEPARATORS = re.compile` |
| [drift_reachability](modules/drift_reachability.md) | `_Node = TypeVar` |
| [drift_report](modules/drift_report.md) | `_SHA = re.compile` |
| [drift_sections](modules/drift_sections.md) | `_JSON_TOKENS = re.compile` |
| [drift_snapshots](modules/drift_snapshots.md) | `_OID = re.compile`, `_TEAM = TEAM_CONFIG_PATH.as_posix` |
| [drift_traversal](modules/drift_traversal.md) | `_UNKNOWN = _Effect` |
| [drift_view_projection](modules/drift_view_projection.md) | `_ENTRY_POINT = re.compile` |
| [entrypoints](modules/entrypoints.md) | `_CLI_DECORATORS = frozenset`, `_HTTP_DECORATORS = frozenset`, `_MCP_DECORATORS = frozenset`, `_PLUGIN_CATEGORY_RE = re.compile`, `_NODE_HTTP_MODULES = frozenset`, `_GO_HTTP_MODULES = frozenset`, `_GO_HANDLE_FUNC_RE = re.compile`, `_GO_LISTEN_AND_SERVE_RE = re.compile`, `_GO_HTTP_SERVER_RE = re.compile`, `_HASKELL_SERVE_RE = re.compile`, `_HASKELL_WARP_RUN_RE = re.compile` |
| [extraction_service](modules/extraction_service.md) | `_MISSING_INVENTORY_REQUEST = object`, `_INVALID_DIFF_PATH = object` |
| [extractor_helpers](modules/extractor_helpers.md) | `GO_BUILD_RECIPE = ' '.join` |
| [flow_followup](modules/flow_followup.md) | `_BASIS_RE = re.compile` |
| [flow_overview](modules/flow_overview.md) | `_CALL_KINDS = frozenset` |
| [health_contract](modules/health_contract.md) | `FRESHNESS_STATES = frozenset`, `COMPARABLE_STATES = frozenset`, `_HASH = re.compile`, `_ID = re.compile` |
| [health_policy](modules/health_policy.md) | `_spec = importlib.util.spec_from_file_location`, `ac = importlib.util.module_from_spec`, `_spec.loader.exec_module`, `_HASH = re.compile`, `_SHA = re.compile` |
| [helper_runtime](modules/helper_runtime.md) | `_CONFIGURATION = ContextVar`, `_OPERATION = ContextVar` |
| [implementation_evidence](modules/implementation_evidence.md) | `_HASH = re.compile` |
| [imports](modules/imports.md) | `_GO_MODULE_EXCLUDED_DIRS = frozenset`, `_TS_CONFIG_EXCLUDED_DIRS = frozenset` |
| [instruction_ownership](modules/instruction_ownership.md) | `_ALL_PROFILES = tuple`, `_MAINTENANCE = _topic`, `_SURFACES_NAMING = _topic`, `_PUBLISHING = _topic`, `_EXTRACTORS = _topic`, `_ROUTER_TOPICS = tuple`, `_INSTALLED_REFERENCE_PATH = re.compile`, `_REFERENCE_ROOT_TOPIC_PATH = re.compile` |
| [inventory_cache](modules/inventory_cache.md) | `METADATA_ONLY_LANGUAGES = frozenset`, `LOCAL_FACT_LANGUAGES = frozenset` |
| [knowledge_orchestration](modules/knowledge_orchestration.md) | `_COMPONENT_PART_RE = re.compile`, `_RUNTIME_POLICY_KEYS = frozenset`, `_DEPENDENCY_GRAPH_DETAILS = frozenset`, `_COMMITTED_STATE_TOKEN = object` |
| [knowledge_projection](modules/knowledge_projection.md) | `_EVALUATED_FRESHNESS_DISCLOSURE_RE = re.compile`, `_RESERVED_EXTENSION_KEYS = frozenset`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_TRAVERSAL_RE = re.compile`, `_EMBEDDED_ABSOLUTE_RE = re.compile`, `_RAW_VCS_REMOTE_RE = re.compile`, `_CONTROL_RE = re.compile`, `_EVALUATED_REVISION_RE = re.compile`, `_LIMITATION_CODE_RE = re.compile`, `_QUALIFIED_RELATIONSHIP_KIND_RE = re.compile`, `_SAFE_TOKEN_RE = re.compile`, `_REVIEW_EXPIRY_REASONS = frozenset`, `_REVIEW_STATES = frozenset`, `_MACHINE_INVALIDATION_REASONS = frozenset`, `_OMISSION_FIELDS = frozenset`, `_BASE_WARNING_VALUES = frozenset` |
| [knowledge_reuse](modules/knowledge_reuse.md) | `_STABLE_IMPLEMENTATION_GAPS = frozenset` |
| [lint_service](modules/lint_service.md) | `MERMAID_CLICK_RE = re.compile`, `MERMAID_NODE_RE = re.compile`, `_CountKey = TypeVar`, `_REFRESH_OWNED_CATEGORIES = frozenset` |
| [maintenance_queue](modules/maintenance_queue.md) | `_AUTHORING_HINTS = frozenset` |
| [mcp_server](modules/mcp_server.md) | `_SEARCH_KINDS = set`, `_QUALIFIED_GRAPH_KIND_RE = re.compile` |
| [merge_conflicts](modules/merge_conflicts.md) | `_DAY = re.compile` |
| [merged_pages](modules/merged_pages.md) | `_NUMBERED = re.compile`, `_LINK = re.compile` |
| [merged_surfaces](modules/merged_surfaces.md) | `_ENTRY_POINT = re.compile`, `_FILE_IN_NAME = re.compile`, `_LINKED_PAGE = re.compile` |
| [migrate_runtime](modules/migrate_runtime.md) | `_LINK_RE = re.compile`, `_HEADING_RE = re.compile`, `_LOCATION_RE = re.compile`, `_PATH_RE = re.compile` |
| [module_retirement](modules/module_retirement.md) | `_HEADER = STALE_HEADER.encode` |
| [obsidian](modules/obsidian.md) | `MARKDOWN_LINK_RE = re.compile`, `WIKILINK_RE = re.compile`, `LOCATION_RE = re.compile`, `PATH_RE = re.compile`, `LLM_WIKI_FRONTMATTER_RE = re.compile`, `PROJECTED_FRONTMATTER_KEY_RE = re.compile`, `PROJECTED_KNOWLEDGE_FRONTMATTER_KEY_RE = re.compile`, `LLM_WIKI_FRESHNESS_RE = re.compile`, `TOP_LEVEL_PROJECTED_FRONTMATTER_KEY_RE = re.compile`, `TOP_LEVEL_PROJECTED_KNOWLEDGE_FRONTMATTER_KEY_RE = re.compile`, `FRONTMATTER_END_BYTES_RE = re.compile` |
| [plugins](modules/plugins.md) | `_ID_RE = re.compile`, `_MODULE_RE = re.compile`, `_ATTR_RE = re.compile`, `_PROMPT_GIT_MUTATION_RE = re.compile`, `_RUNTIME_CACHE_DIRECTORIES = frozenset`, `_PLUGIN_LOAD_LOCK = threading.RLock` |
| [publication_candidate](modules/publication_candidate.md) | `_HASH = re.compile`, `_REVISION = re.compile` |
| [publication_config](modules/publication_config.md) | `_METADATA_DIRECTORIES = frozenset`, `_IDENTIFIER = re.compile`, `_REPOSITORY = re.compile`, `_ANCHOR = re.compile`, `_GLOB = re.compile` |
| [publication_contracts](modules/publication_contracts.md) | `_TOPIC_ID = re.compile` |
| [publication_links](modules/publication_links.md) | `_PRIVATE_COMPONENTS = frozenset`, `_WIKI_LINK = re.compile`, `_REFERENCE = re.compile`, `_ESCAPE = re.compile`, `_FORMAT_TAGS = frozenset` |
| [publication_targets](modules/publication_targets.md) | `GITHUB_WIKI_TARGET = GitHubWikiTarget`, `DEFAULT_PUBLICATION_TARGETS = PublicationTargetRegistry`, `_ACTIVE_TARGETS = ContextVar` |
| [python_implementation](modules/python_implementation.md) | `_HASH = re.compile`, `_LOCATIONS = frozenset` |
| [python_stdlib](modules/python_stdlib.md) | `_PYTHON_STDLIB_FALLBACK = frozenset` |
| [reference_providers](modules/reference_providers.md) | `_TOKEN = re.compile`, `_BUILTIN_TYPES = tuple` |
| [resource_diagnostics](modules/resource_diagnostics.md) | `_MISSING_ERRNO = object`, `_ENOSPC = getattr`, `_EMFILE = getattr`, `_ENFILE = getattr`, `_ENOMEM = getattr`, `_EAGAIN = getattr` |
| [services_schema](modules/services_schema.md) | `_SCHEMA_PROFILE_MARKER_RE = re.compile`, `_SOURCE_READING_RECIPE_COMMANDS = frozenset` |
| [site_export](modules/site_export.md) | `SUPPORTED_SITE_FORMATS = frozenset`, `SUPPORTED_SITE_PROFILES = frozenset`, `SUPPORTED_KNOWLEDGE_METADATA = frozenset`, `SITE_PUBLICATION_STATES = frozenset`, `MARKDOWN_LINK_RE = re.compile`, `_RAW_MEDIA_HTML_RE = re.compile`, `FRONT_MATTER_KEY_RE = re.compile` |
| [site_html_check](modules/site_html_check.md) | `SUPPORTED_LINK_MODES = frozenset`, `_IGNORED_SCHEMES = frozenset`, `_HREF_TAGS = frozenset`, `_MEDIA_SRC_TAGS = frozenset` |
| [skills](modules/skills.md) | `REFERENCE_DEPENDENT_SKILLS = frozenset` |
| [source_snapshot](modules/source_snapshot.md) | `_UNSET_EXPECTED_SELECTION_INPUTS = object` |
| [storage_usage](modules/storage_usage.md) | `_AGED = frozenset` |
| [sync_analysis_storage](modules/sync_analysis_storage.md) | `_CATALOG_SCHEMAS = frozenset`, `_HASH = re.compile` |
| [sync_runtime](modules/sync_runtime.md) | `_OUTCOME = ContextVar`, `_FLOW_CATEGORY_RE = re.compile`, `_GENERATED_ENTRY_POINT_RE = re.compile` |
| [task_context](modules/task_context.md) | `_LIVE_FACETS = frozenset`, `_NATIVE_FACETS = frozenset` |
| [unfinished_merges](modules/unfinished_merges.md) | `_SQUASHED = re.compile`, `_COPIED = re.compile` |
| [unrecorded_pages](modules/unrecorded_pages.md) | `_ANOTHER_CONTENT = sha256_bytes`, `_UNKNOWN = ManifestTombstone` |
| [versioning](modules/versioning.md) | `VERSION_RE = re.compile`, `_TABLE_RE = re.compile` |
| [wiki_git_delivery](modules/wiki_git_delivery.md) | `_OID = re.compile` |
| [wiki_git_policy](modules/wiki_git_policy.md) | `_GIT_REPOSITORY_REDIRECTION_ENV = frozenset` |
| [wiki_merge](modules/wiki_merge.md) | `_ENTRY_POINT = re.compile`, `_MODULE_LINK = re.compile` |
| [workflow_migration](modules/workflow_migration.md) | `_NEUTRAL_FLOW_BEHAVIOR_RE = re.compile`, `_NEUTRAL_WORKFLOW_BEHAVIOR_RE = re.compile`, `_HREF = re.compile`, `_SUFFIX = re.compile` |
| [analysis_compatibility](modules/analysis_compatibility.md) | `POLICIES = frozenset`, `_ACTIVE = ContextVar`, `_HASH = re.compile`, `_FIELDS = frozenset`, `_P = ParamSpec`, `_R = TypeVar` |
| [canonical_json](modules/canonical_json.md) | `_ESCAPED = re.compile`, `_SHORT = frozenset` |
| [concept_identity](modules/concept_identity.md) | `_BUNDLE_ID_RE = re.compile`, `_QUALIFIED_KIND_RE = re.compile`, `_NATURAL_KEY_PREFIX_RE = re.compile`, `_NATURAL_KEY_PAYLOAD_RE = re.compile`, `_PERCENT_ESCAPE_RE = re.compile`, `_INVALID_PERCENT_RE = re.compile`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_URI_SCHEME_RE = re.compile`, `_COLLISION_CODE_RE = re.compile`, `_COLLISION_COORDINATE_TYPE_RE = re.compile`, `_UID_RE = re.compile`, `_RecordT = TypeVar` |
| [context_budget_format](modules/context_budget_format.md) | `_COMMON_FIELDS = frozenset`, `_ACCOUNTING_FIELDS = frozenset`, `_BUDGET_MODES = frozenset`, `_METADATA_REQUIRED = frozenset`, `_METADATA_OPTIONAL = frozenset`, `_CHANGE_FIELDS = frozenset`, `_SHA256 = re.compile`, `_COMMIT = re.compile`, `_REFUSAL_FIELDS = frozenset`, `_SELECTION_POLICIES = frozenset`, `_NATIVE_MODES = frozenset`, `_NATIVE_STATUSES = frozenset`, `_NATIVE_AVAILABILITY = frozenset`, `_NATIVE_COLLECTIONS = frozenset`, `_COMPONENT_FIELDS = frozenset`, `_COMPACT_COMPONENT_FIELDS = frozenset` |
| [context_knowledge_contract](modules/context_knowledge_contract.md) | `_LIFECYCLE_FIELDS = frozenset`, `_EVIDENCE_FIELDS = frozenset`, `_LIFECYCLE_EVIDENCE_FIELDS = frozenset`, `_CONTRACT_FIELDS = frozenset`, `_CONTRACT['lifecycle_evidence_matrix'] = [{'lifecycle_state': lifecycle['state'], 'evidence_state': evidence['state'], 'rendered_profile': lifecycle['rendered_profile'], 'read_only_knowledge': evidence['read_only_knowledge'], 'fallback_evidence': list(evidence['fallback_evidence']), 'mutation_permission': 'none', 'signals': _combined_signals(lifecycle, evidence), 'recovery_routes': _combined_recovery_routes(lifecycle, evidence)} for lifecycle in _CONTRACT['lifecycle_matrix'] for evidence in _CONTRACT['evidence_matrix']]`, `_CANONICAL_CONTRACT = deepcopy`, `_CANONICAL_CONTRACT_JSON = json.dumps`, `_CURRENT_CANONICAL_CONTRACT = deepcopy`, `_CURRENT_CANONICAL_CONTRACT['schema_version'] = CONTEXT_KNOWLEDGE_CONTRACT_SCHEMA_VERSION`, `_CURRENT_CANONICAL_CONTRACT['runtime_state']['default_packet_schema'] = QUALIFIED_CONTEXT_PACKET_KNOWLEDGE_SCHEMA_VERSION`, `_CURRENT_CANONICAL_CONTRACT['versioning']['packet_default'] = {**_PACKET_DEFAULTS, 'introduced_in': '3.0.0', 'legacy_interfaces': ['cli', 'python-api']}`, `_CURRENT_CANONICAL_CONTRACT['request']['omitted_behavior'] = 'interface-specific'`, `_CURRENT_CANONICAL_CONTRACT['request']['normalization']['omitted'] = 'interface-specific-default'`, `_CURRENT_CANONICAL_CONTRACT['interfaces']['packet']['default'] = 'auto'`, `_CURRENT_CANONICAL_CONTRACT['interfaces']['packet']['omission'] = 'use-current-v2-packet'`, `_CURRENT_CANONICAL_CONTRACT_JSON = json.dumps`, `validate_context_knowledge_contract`, `validate_context_knowledge_contract` |
| [context_packet](modules/context_packet.md) | `SOURCE_DETAIL_LEVELS = MappingProxyType`, `_LIMITATION_RE = re.compile`, `_COVERAGE_LIMITATION_RE = re.compile`, `_PORTABLE_URI_RE = re.compile`, `_RFC3986_URI_RE = re.compile`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_PACKET_TOP_LEVEL_FIELDS = frozenset`, `_LEGACY_PACKET_CONTRACT = _PacketWireContract`, `_KNOWLEDGE_PACKET_CONTRACT = _PacketWireContract`, `_COMPACT_PACKET_CONTRACT = replace`, `_PACKET_CONTRACT_BY_SCHEMA = MappingProxyType`, `DEFAULT_ACCEPTED_GENERATORS = frozenset`, `_ACCEPTED_GENERATORS = ContextVar`, `_BUILDER_NAMES = frozenset` |
| [context_request_format](modules/context_request_format.md) | `_QUALIFIED_RELATIONSHIP_KIND_RE = re.compile` |
| [context_response_format](modules/context_response_format.md) | `_DETAIL_LEVELS = frozenset`, `_PRIORITIES = frozenset`, `_SUCCESS_REQUIRED = frozenset`, `_SUCCESS_OPTIONAL = frozenset`, `_KNOWLEDGE_ERROR_FIELDS = frozenset`, `_AVAILABILITY = frozenset` |
| [llm_wiki_engine_contracts](modules/llm_wiki_engine_contracts.md) | `SUPPORTED_DOCUMENTATION_KNOWLEDGE_MODES = frozenset` |
| [engine](modules/engine.md) | `_ENGINE_INTEGRATIONS = IntegrationSet`, `_P = ParamSpec`, `_R = TypeVar` |
| [engine_events](modules/engine_events.md) | `EVENT_KINDS = frozenset`, `_EVENT_FIELDS = frozenset`, `_CURRENT = ContextVar` |
| [filesystem_guard](modules/filesystem_guard.md) | `_EXPECTED_EXISTING_UNSET = object` |
| [host](modules/host.md) | `ALL_CAPABILITIES = frozenset`, `_DEFAULT = Host`, `_ACTIVE = ContextVar` |
| [immutable](modules/immutable.md) | `_T = TypeVar` |
| [implementation_summary](modules/implementation_summary.md) | `SCOPES = frozenset`, `ANALYSIS_SCOPES = frozenset`, `UNAVAILABLE_REASONS = frozenset`, `SUMMARY_FIELDS = frozenset` |
| [integrations](modules/integrations.md) | `CAPABILITIES = MappingProxyType`, `_MODULE = re.compile`, `DEFAULT_INTEGRATIONS = IntegrationSet`, `_SCOPE = ContextVar` |
| [knowledge_artifacts](modules/knowledge_artifacts.md) | `_KNOWLEDGE_SCHEMA_VERSION_RE = re.compile`, `_SURFACE_SCHEMA_VERSION_RE = re.compile` |
| [knowledge_consumption](modules/knowledge_consumption.md) | `_MACHINE_SCOPE_KINDS = frozenset`, `_MACHINE_INVALIDATION_REASONS = frozenset`, `_MACHINE_RESULT_VALUES = frozenset`, `_MACHINE_CHECKER_ID_RE = re.compile`, `_MACHINE_CHECKER_VERSION_RE = re.compile`, `_MACHINE_CODE_RE = re.compile`, `_MACHINE_SCOPE_UID_RE = re.compile`, `_MACHINE_SUBJECT_RE = re.compile` |
| [knowledge_coverage](modules/knowledge_coverage.md) | `_KINDS = frozenset` |
| [knowledge_envelope](modules/knowledge_envelope.md) | `_REPOSITORY_IDENTITY_RE = re.compile`, `_EVALUATED_REVISION_RE = re.compile`, `_LIMITATION_CODE_RE = re.compile`, `_COMPONENT_ID_RE = re.compile`, `_INPUT_KIND_RE = re.compile`, `_WINDOWS_DRIVE_PREFIX_RE = re.compile`, `_MALFORMED_PERCENT_RE = re.compile`, `_SCP_REMOTE_RE = re.compile`, `_EFFECTIVE_LINE_ENDING_CONFIG_KEYS = frozenset`, `_CORE_EOL_VALUES = frozenset` |
| [knowledge_evidence](modules/knowledge_evidence.md) | `_SHA256_RE = re.compile`, `_COMPONENT_ID_RE = re.compile`, `_UNKNOWN_REASON_RE = re.compile`, `_SUPPORTED_OBSERVATION_LANGUAGES = frozenset`, `_LOCATION_ONLY_KEYS = frozenset`, `_POINTER_FIELDS = frozenset` |
| [knowledge_freshness](modules/knowledge_freshness.md) | `_STRUCTURAL_PAGE_KINDS = frozenset`, `_REASON_DESCRIPTIONS = MappingProxyType`, `KNOWN_FRESHNESS_REASON_CODES = frozenset`, `FRESHNESS_REASON_STATES = MappingProxyType` |
| [knowledge_governance](modules/knowledge_governance.md) | `MUTATION_LOCK_FILENAMES = frozenset`, `ALIAS_TYPES = frozenset`, `ACTOR_KINDS = frozenset`, `REVIEW_EVIDENCE_MODES = frozenset`, `REVIEW_EXPIRY_REASONS = frozenset`, `_SAFE_ID_RE = re.compile`, `_EVENT_ID_RE = re.compile`, `_MACHINE_CODE_RE = re.compile`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_CONTROL_RE = re.compile`, `_SENSITIVE_RE = re.compile`, `_MISSING = object`, `_GIT_CONFIG_SECTION = re.compile` |
| [knowledge_graph](modules/knowledge_graph.md) | `_QUALIFIED_NAME_RE = re.compile`, `_LIMITATION_RE = re.compile`, `_CONTROL_RE = re.compile`, `_URI_RE = re.compile`, `_OBJECT_ERROR = partial`, `_OBJECT_KEYS_ERROR = partial`, `_ARRAY_ERROR = partial`, `_NAME_ERROR = partial`, `_HASH_ERROR = partial`, `_NONNEGATIVE_ERROR = partial`, `_POSITIVE_ERROR = partial` |
| [knowledge_index](modules/knowledge_index.md) | `_WINDOWS_ABSOLUTE_RE = re.compile`, `_MALFORMED_PERCENT_RE = re.compile`, `_MANIFEST_STRUCTURAL_PAGE_KINDS = frozenset`, `_STRUCTURAL_PAGE_KINDS = frozenset`, `_LINK_SYNTAX_VALUES = frozenset`, `_INDEX_VALIDATION_OPERATION = ContextVar`, `_INDEX_RECEIPT_ISSUER = object` |
| [knowledge_kinds](modules/knowledge_kinds.md) | `_QUALIFIED_NAME_RE = re.compile`, `_BUILTIN_CONCEPT_KINDS = frozenset`, `_BUILTIN_RELATIONSHIP_KINDS = frozenset`, `_BUILTIN_GRAPH_KINDS = frozenset`, `_BUILTIN_CONCEPT_SPECS = _builtin_concept_specs`, `_BUILTIN_RELATIONSHIP_SPECS = tuple`, `_BUILTIN_GRAPH_SPECS = tuple`, `DEFAULT_KINDS = KindRegistry`, `_ACTIVE_KINDS = ContextVar` |
| [knowledge_links](modules/knowledge_links.md) | `_MALFORMED_PERCENT_RE = re.compile`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_URI_CHARS_RE = re.compile` |
| [knowledge_model](modules/knowledge_model.md) | `_QUALIFIED_NAME_RE = re.compile`, `_REPOSITORY_IDENTITY_RE = re.compile`, `_EVALUATED_REVISION_RE = re.compile`, `_LIMITATION_CODE_RE = re.compile`, `_PERCENT_ESCAPE_RE = re.compile`, `_COMPONENT_ID_RE = re.compile`, `_URI_CHAR_RE = re.compile`, `_MISSING = object`, `_OBJECT_ERROR = partial`, `_OBJECT_KEYS_ERROR = partial`, `_UTF8_ERROR = partial`, `_ARRAY_ERROR = partial`, `_STRING_ERROR = partial`, `_NONEMPTY_ERROR = partial`, `_NONNEGATIVE_ERROR = partial`, `_LOCATION_BOUNDS_ERROR = partial`, `_POSITIVE_ERROR = partial`, `_HASH_ERROR = partial`, `PAGE_KIND_TO_CONCEPT_KIND = MappingProxyType`, `_SURFACE_KIND_BY_PAGE_KIND = MappingProxyType`, `_EnumT = TypeVar` |
| [knowledge_observability](modules/knowledge_observability.md) | `_FRESHNESS_COUNT_KEYS = frozenset`, `_EVIDENCE_ISSUE_KEYS = frozenset`, `_PHASE_DURATION_KEYS = frozenset`, `_REASON_VALUES = frozenset`, `_DEGRADED_REASON_VALUES = frozenset`, `_UNSUPPORTED_REASON_VALUES = frozenset`, `BASIS_INCOMPATIBLE_HINTS = MappingProxyType`, `BASIS_INCOMPATIBLE_REASON_CODES = frozenset` |
| [knowledge_packs](modules/knowledge_packs.md) | `LOCAL_PACK_PROFILES = frozenset`, `INDEX_PAGE_NAME = re.compile`, `FINE_FORMATS = frozenset`, `INDEX_NAME = re.compile`, `PACK_NAME = re.compile`, `_BITS = re.compile`, `_HEX = re.compile`, `_MEMBER = re.compile`, `_LOCAL_HEADER = struct.Struct`, `_END = struct.Struct`, `_CENTRAL = struct.Struct` |
| [knowledge_reuse_format](modules/knowledge_reuse_format.md) | `_HASH_FIELDS = frozenset` |
| [knowledge_storage](modules/knowledge_storage.md) | `_HASH = re.compile`, `_PREFIX = re.compile`, `_RESERVED = frozenset`, `_INTERN_FIELDS = frozenset` |
| [knowledge_storage_lifecycle](modules/knowledge_storage_lifecycle.md) | `_OBJECT_NAME = re.compile` |
| [knowledge_validators](modules/knowledge_validators.md) | `DEFAULT_VALIDATORS = ValidatorRegistry`, `_ACTIVE_VALIDATORS = ContextVar` |
| [layout](modules/layout.md) | `DEFAULT_LAYOUT = Layout` |
| [lockfile](modules/lockfile.md) | `_CONTENTION_ERRNOS = frozenset`, `_WINDOWS_CONTENTION_ERRORS = frozenset` |
| [maintenance_projection](modules/maintenance_projection.md) | `_HASH = re.compile` |
| [maintenance_protocol](modules/maintenance_protocol.md) | `_OWNED_STORAGE = ContextVar`, `_OWNED_GOVERNANCE = ContextVar`, `_STORAGE_STAGING_ISSUER = object` |
| [maintenance_queue_format](modules/maintenance_queue_format.md) | `_HASH = re.compile` |
| [maintenance_recovery](modules/maintenance_recovery.md) | `_HEX = re.compile` |
| [maintenance_state](modules/maintenance_state.md) | `_RECONCILIATION_OWNER = ContextVar` |
| [maintenance_status](modules/maintenance_status.md) | `_HASH = re.compile`, `ANALYSIS_SCOPES = frozenset`, `SUMMARY_FIELDS = frozenset` |
| [maintenance_status_format](modules/maintenance_status_format.md) | `_HASH = re.compile`, `_RECORD_ID = re.compile` |
| [manifest_storage](modules/manifest_storage.md) | `OBJECT_NAME = re.compile`, `_SEGMENT_ANCHOR = re.compile` |
| [markdown_sections](modules/markdown_sections.md) | `GENERATED_INDEX_INTROS = frozenset`, `_ATX_HEADING_RE = re.compile`, `_FENCE_OPEN_RE = re.compile`, `_COMMENT_OPEN_RE = re.compile`, `_NOTE_RE = re.compile`, `_RELATIONSHIP_RE = re.compile`, `_AUTO_GENERATED_RE = re.compile`, `_INDEX_GENERATED_HEADINGS = frozenset`, `_INDEX_LINK_RE = re.compile`, `_INDEX_OTHER_LINE_RE = re.compile` |
| [normalization_diagnostics](modules/normalization_diagnostics.md) | `MISSING_VALUE = object` |
| [pack_interfaces](modules/pack_interfaces.md) | `PAGE_REQUEST_KINDS = frozenset`, `_ENTRY_POINT = re.compile`, `_ACTIVE_PACK = ContextVar` |
| [packet_field_policy](modules/packet_field_policy.md) | `SCALAR = FieldPolicy`, `STRUCTURAL_PATH_FIELDS = frozenset`, `PUBLIC_URI_FIELDS = frozenset`, `REPOSITORY_KEY_SPACES = frozenset`, `REPOSITORY_LIST_SPACES = frozenset`, `FILTERS = _record`, `BOUND = _record`, `SOURCE_BOUNDS = _record`, `FRESHNESS = _record`, `IMPLEMENTATION = _record`, `MAINTENANCE = _record`, `ENDPOINT = _record`, `COVERAGE = _record`, `CONCEPT = _record`, `PAGE = _record`, `RELATIONSHIP = _record`, `KNOWLEDGE = _record`, `BASIS = _record`, `RECEIPT = _record`, `PRIORITY_COUNTS = _record`, `COMPACT_METADATA = _record`, `POLICIES = MappingProxyType` |
| [paths](modules/paths.md) | `_TEST_DIRECTORY_NAMES = frozenset`, `_TEST_FILE_STEMS = frozenset` |
| [progress](modules/progress.md) | `_CURRENT = contextvars.ContextVar`, `_LABEL = re.compile`, `_COUNTERS = frozenset`, `_F = TypeVar` |
| [query_request_format](modules/query_request_format.md) | `_UNSET_LIVE_SELECTION_INPUTS = object` |
| [query_result_format](modules/query_result_format.md) | `_QUERY_STRING_FIELDS = frozenset`, `_QUERY_NULLABLE_STRING_FIELDS = frozenset`, `_QUERY_COUNT_FIELDS = frozenset`, `_QUERY_BOOLEAN_FIELDS = frozenset`, `_QUERY_OBJECT_FIELDS = frozenset`, `_QUERY_NULLABLE_OBJECT_FIELDS = frozenset`, `_QUERY_STRING_LIST_FIELDS = frozenset`, `_QUERY_OBJECT_LIST_FIELDS = frozenset`, `_QUERY_ENVELOPE_FIELDS = frozenset`, `_SEARCH_ENVELOPE_FIELDS = frozenset`, `_SEARCH_RANKED_FIELDS = frozenset`, `_SEARCH_CURRENT_FIELDS = frozenset`, `_SEARCH_MATCH_FIELDS = frozenset`, `_SEARCH_RANKED_MATCH_FIELDS = frozenset`, `_SEARCH_SECTION_FIELDS = frozenset` |
| [redaction](modules/redaction.md) | `SENSITIVE_KEYS = frozenset`, `SENSITIVE_KEY_RE = re.compile`, `PRIVATE_KEY_BLOCK_RE = re.compile`, `SENSITIVE_ASSIGNMENT_RE = re.compile`, `SENSITIVE_NATURAL_LANGUAGE_RE = re.compile`, `_REDACTION_SENSITIVE_ASSIGNMENT_RE = re.compile`, `_REDACTION_SENSITIVE_NATURAL_LANGUAGE_RE = re.compile`, `URI_USERINFO_RE = re.compile`, `PROJECTION_URI_USERINFO_RE = re.compile`, `_REDACTABLE_URI_USERINFO_RE = re.compile`, `_REDACTABLE_PROJECTION_URI_USERINFO_RE = re.compile`, `LIKELY_SECRET_RE = re.compile`, `CREDENTIAL_VALUE_RE = re.compile`, `_AUTHORIZATION_VALUE_RE = re.compile` |
| [search_discovery](modules/search_discovery.md) | `_SHA = re.compile`, `_REVIEW_FIELDS = frozenset`, `_REVIEW_REQUIRED = frozenset`, `_BOUND_FIELDS = frozenset` |
| [search_lexical](modules/search_lexical.md) | `_SEMANTIC = frozenset`, `_DEFINITIONS = frozenset`, `_INVENTORY = frozenset`, `_FLOW_INVENTORY = frozenset`, `_FLOW_PLACEHOLDER = re.compile`, `_LINK = re.compile`, `_SYMBOL = re.compile`, `_ENTRY_POINT = re.compile`, `_ENTRY_SOURCE = re.compile` |
| [search_rank](modules/search_rank.md) | `_STOP_WORDS = frozenset`, `_WORDS = re.compile`, `_SYMBOL = re.compile`, `_LINK = re.compile` |
| [search_service](modules/search_service.md) | `SEARCH_KINDS = frozenset` |
| [section_ownership](modules/section_ownership.md) | `_INDEX_GENERATED_HEADINGS = frozenset`, `_ENTITY_GENERATED_HEADINGS = frozenset`, `_ENTITY_MIXED_HEADINGS = frozenset`, `_MODULE_GENERATED_HEADINGS = frozenset`, `_MODULE_MIXED_HEADINGS = frozenset`, `_WORKFLOW_GENERATED_HEADINGS = frozenset`, `_FLOW_GENERATED_HEADINGS = frozenset`, `_API_GENERATED_HEADINGS = frozenset`, `_DEPENDENCIES_GENERATED_HEADINGS = frozenset`, `_LOAD_ORDER_GENERATED_HEADINGS = frozenset`, `_INFRASTRUCTURE_GENERATED_HEADINGS = frozenset`, `_HTTP_OPERATION_HEADING_RE = re.compile`, `_LOG_DATE_HEADING_RE = re.compile`, `_HEADER_LINE_RE = re.compile` |
| [source_selection](modules/source_selection.md) | `_UNSET_SELECTION_INPUTS = object`, `_SOURCE_SELECTION_ORIGINS = frozenset`, `_GLOB_CHARACTERS = frozenset`, `_SHA256_RE = re.compile` |
| [storage_receipts](modules/storage_receipts.md) | `_HEX = re.compile` |
| [surface_index_format](modules/surface_index_format.md) | `SURFACE_PAGE_KINDS = tuple`, `SURFACE_ROOT_KINDS = frozenset`, `_TOP_FIELDS = frozenset`, `_PAGE_FIELDS = frozenset`, `_COUNT_FIELDS = frozenset`, `_ASSET_COUNT_FIELDS = frozenset`, `_FLOW_REQUIRED = frozenset`, `_FLOW_OPTIONAL = frozenset`, `_ENTRY_POINT_FIELDS = frozenset`, `_SOURCE_HASH = re.compile` |
| [sync_manifest](modules/sync_manifest.md) | `_REASON_RE = re.compile`, `_CONCEPT_PAGE_RE = re.compile`, `RECOGNISED_GENERATION_INPUT_RECORDS = frozenset` |
| [sync_retained_links](modules/sync_retained_links.md) | `_MODULE_LINE_RE = re.compile` |
| [task_contract](modules/task_contract.md) | `FACETS = frozenset`, `ANCHOR_KINDS = frozenset`, `TASK_KINDS = frozenset` |
| [validation](modules/validation.md) | `_WINDOWS_ABSOLUTE_RE = re.compile`, `_WINDOWS_DRIVE_PREFIX_RE = re.compile`, `_WINDOWS_RESERVED_NAMES = frozenset`, `_WINDOWS_FORBIDDEN_PATH_CHARS = frozenset`, `_UNSAFE_PAGE_COMPONENT_RE = re.compile`, `_SHA256_RE = re.compile`, `_ZERO_UTC_OFFSET = timedelta`, `_PATH_SYNTAX = OrderedDict`, `_PATH_SYNTAX_LOCK = RLock`, `_ASCII_CONTROL = re.compile`, `_ASCII_CONTROL_DELETE = re.compile`, `_EnumValue = TypeVar` |
| [verification_contracts](modules/verification_contracts.md) | `_CHECKER_ID_RE = re.compile`, `_CHECKER_VERSION_RE = re.compile`, `_MACHINE_CODE_RE = re.compile`, `_ANCHOR_ID_RE = re.compile`, `_SCOPE_UID_RE = re.compile`, `_WINDOWS_ABSOLUTE_RE = re.compile`, `_DIAGNOSTIC_SUBJECT_RE = re.compile`, `_CHECKER_REGISTRY = MappingProxyType` |
| [wiki_media](modules/wiki_media.md) | `IMAGE_EXTENSIONS = frozenset`, `VIDEO_EXTENSIONS = frozenset`, `_MARKDOWN_TITLE_RE = re.compile`, `_AUTHORITY_USERINFO_RE = re.compile`, `_URI_AUTHORITY_PREFIX_RE = re.compile`, `_URI_TOKEN_START_RE = re.compile`, `_REFERENCE_DEFINITION_RE = re.compile`, `_REFERENCE_IMAGE_RE = re.compile`, `_README_ASSET_RE = re.compile`, `_MERMAID_CLICK_RE = re.compile` |
| [wiki_surface](modules/wiki_surface.md) | `_PAGE_ID_RE = re.compile`, `_ASSET_SURFACE = WikiAssetSurface` |
| [wiki_surface_index](modules/wiki_surface_index.md) | `_MERMAID_CLICK_RE = re.compile`, `_MARKDOWN_PATH_RE = re.compile` |
| [wiki_write_basis](modules/wiki_write_basis.md) | `ACTIVE_WRITE_BASIS = ContextVar`, `ACTIVE_SYNC_JOURNAL = ContextVar`, `ACTIVE_BOOTSTRAP_JOURNAL = ContextVar` |

## Factory / wiring

<!-- Heuristic, name-based detection of app-factory / wiring functions. -->

| Function | Kind | Module |
|----------|------|--------|
| `setup` | wiring | [provider](modules/provider.md) |
| `create_oci_admission_probe_environment` | factory | [broker](modules/broker.md) |
| `create_review_ledger` | factory | [documentation_review](modules/documentation_review.md) |
| `create_mcp_server` | factory | [mcp_server](modules/mcp_server.md) |
| `create_private_windows_directory` | factory | [filesystem_guard](modules/filesystem_guard.md) |

## Notes

The packaged console entry point calls `llm_wiki_cli.cli:main`; the numbered
list is dependency-first import ordering, not the order in which commands run.
Most listed import-time calls construct immutable constants, regular
expressions, compatibility aliases, or type helpers. Command work begins only
after parser dispatch.

Optional and derived integrations deliberately have different boundaries.
`mcp_cmd` delays importing the MCP service until the command is invoked, so the
base CLI does not require the optional SDK. `src_main` is the Obsidian
TypeScript source, while `llm-wiki_main` is its compiled CommonJS bundle; their
positions do not describe an application startup sequence. The
`render_summary` integration is a standalone GitHub runner script.

Every module has a determinate position: no group imports itself into a cycle
while loading, so this order is complete rather than partial. The ordering
counts only imports that execute on load — imports written inside a function or
under `TYPE_CHECKING` constrain nothing, which is why the calibration and
documentation-run packages sort normally despite referring to each other. Avoid
adding observable import-time work; prefer explicit constructors and command
entry points. Runtime plugin discovery and lazy transports can still introduce
edges that this static projection cannot show. Use
[dependencies](dependencies.md) for fan-in, fan-out, package reconciliation, and
the groups that are cyclic only through deferred imports.

Class-body imports join eager ordering only when the class definition is outside a function and a recognized type-only guard. A class constructed inside a function retains deferred scope; imports under TYPE_CHECKING remain outside eager ordering.
