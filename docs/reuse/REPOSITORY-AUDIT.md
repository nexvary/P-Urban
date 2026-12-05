# Repository audit

On 5 December 2026, four candidate repositories were inspected in read-only checkouts. The audit checked GitHub metadata, default branch revisions, tracked licence files and the implementation of representative components. All source worktrees were clean after inspection. Private repository paths, revisions and detailed component evidence are held in the internal audit.

| Area | Observed | Relevance |
| --- | --- | --- |
| Research and citation | Source-linked evidence, citation and reporting modules are implemented in the inspected snapshot | Separate original source identifiers and locators from explanatory text |
| Real estate | API and structured evidence responses are implemented. A vector-capable development stack is configured | Use a clear data/evidence boundary. Validate any retrieval capability independently |
| Travel | Data schema, validation script and policy documentation were present | Validate licences, source metadata and freshness against the actual assessment manifest |
| Public communications | Laravel access controls and client localisation are implemented. A full audit trail was not verified | Review access and language patterns at prototype stage. Communications features are outside current scope |

The public CX snapshot reviewed is [37b587b9597a8b8ef51fe4175c94959c16907616](https://github.com/nexvary/NEXVARY-CX-Cloud/tree/37b587b9597a8b8ef51fe4175c94959c16907616), with representative files `app/Http/Middleware/EnsureAdmin.php`, `config/permission.php` and `resources/js/i18n.ts`.
