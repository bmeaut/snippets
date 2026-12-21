# SSO AD-group restriction (AuthSCH login limited to listed Schönherz directory groups)
Status: in-progress
Modules: settings, authentication   Brief sources: orchestrator brief (backend-researcher findings R1–R13, user decisions D1–D10, AuthSCH API wiki: scope `directory.sch.bme.hu:groups` → claim `directory.sch.bme.hu:groups/v1`), `docs/technical/my_authsch_userinfo.json` (claim sample with duplicates)

An admin-managed list `system_settings.sso_allowed_ad_groups` limits **AuthSCH** login to users whose `directory.sch.bme.hu:groups/v1` claim contains at least one listed name. `[]` = no restriction (D1). Google and local login are not affected (D3). The check runs only in the OAuth callback (D7), between `build_user_payload` and the first user write. A rejection is a 302 back to the frontend with `error=sso_group_not_allowed` (D5), never JSON.

Line refs below were checked against the current code. Several brief refs were off: `admin_settings_router.py` is 60 lines (GET/PATCH at 20-44), and the `TermsOfServicePublish` validator is at `schemas.py:49-53`.

## Contracts

### Schemas — `app/modules/settings/domain/schemas.py`
- New module constants next to `TERMS_CONTENT_MAX_LENGTH` (line 7): `SSO_ALLOWED_AD_GROUPS_MAX_COUNT = 100`, `SSO_AD_GROUP_NAME_MAX_LENGTH = 200`.
- `SystemSettingBrief` (11-19) gains:
  `sso_allowed_ad_groups: list[str] = Field(default_factory=list, description="AuthSCH login is limited to members of at least one of these Schönherz directory (AD) groups. Empty = no restriction.")`
  The mapper always fills it, so responses always include it.
- `SystemSettingUpdate` (35-42) gains:
  `sso_allowed_ad_groups: Optional[list[str]] = Field(default=None, description="Absent or null = unchanged, [] = remove the restriction. Names are trimmed, blanks dropped, case-insensitive duplicates removed.")`
  It also gets a validator modelled on the `TermsOfServicePublish.strip_content` pattern (49-53):
  ```python
  @field_validator("sso_allowed_ad_groups", mode="after")
  @classmethod
  def normalize_sso_allowed_ad_groups(cls, value: list[str] | None) -> list[str] | None
  ```
  - `None` → `None`.
  - Each item is `strip()`ped, and blank items are dropped.
  - Duplicates are removed by `casefold()`, keeping the first spelling and the original order.
  - A name longer than `SSO_AD_GROUP_NAME_MAX_LENGTH` after stripping → `ValueError("AD group names must be at most 200 characters")`.
  - More than `SSO_ALLOWED_AD_GROUPS_MAX_COUNT` names after normalization → `ValueError("At most 100 AD group names are allowed")`.
  - `mode="after"` lets pydantic reject a non-list or non-string items first.
  - Any of these failures is a 422.
- No change to `HealthResponse` (`app/main.py`, D6). The list is never exposed publicly.

### Interfaces
- `BaseSystemSettingsRepository.update_system_setting` (`settings/domain/interfaces.py:27-38`) gains one trailing keyword. The concrete repository (`sqlalchemy_system_settings_repository.py:36-63`) gets the same signature:
  ```python
  async def update_system_setting(  # noqa: PLR0913
      self,
      maintenance_mode: bool | None = None,
      sso_enabled: bool | None = None,
      local_auth_enabled: bool | None = None,
      registration_enabled: bool | None = None,
      credit_limit: Decimal | None = None,
      max_transaction_amount: Decimal | None = None,
      sso_allowed_ad_groups: list[str] | None = None,
  ) -> SystemSetting
  ```
  Implementation: `if sso_allowed_ad_groups is not None: setting.sso_allowed_ad_groups = list(sso_allowed_ad_groups)`.
  - Use `is not None`, never `if value:`. `[]` must clear the list.
  - Always assign a new list. The JSON column has no mutation tracking, so changing the list in place would never be saved.
- `BaseSystemSettingsService`: no signature change. `SystemSettingsService.update_system_settings` (62-107) passes `sso_allowed_ad_groups=data.sso_allowed_ad_groups` in the repository call at 92-99. It adds no new checks; validation lives in the schema.
- `fill_system_setting_brief` (`settings/mappers.py:9-18`) adds `sso_allowed_ad_groups=list(setting.sso_allowed_ad_groups)`.
- `BaseAuthProvider` (`authentication/providers/base.py`) gets a new non-abstract, **sync** hook, placed next to `post_process_userinfo` (79-87):
  ```python
  def is_login_allowed(self, userinfo_json: dict[str, Any], allowed_ad_groups: list[str]) -> bool:
      """Optional hook: may this provider's user log in under the configured AD-group list? Default: yes."""
      return True
  ```
  - It must be sync. Existing tests use a bare `MagicMock()` provider, so an async hook would make them fail with 401.
  - `GoogleProvider` inherits the default without any code change (D3).
- `AuthSchProvider` (`authentication/providers/authsch_provider.py`):
  - New constants next to `SCHACC_CLAIM` (17): `AD_GROUPS_SCOPE = "directory.sch.bme.hu:groups"` and `AD_GROUPS_CLAIM = "directory.sch.bme.hu:groups/v1"`.
  - `scopes` (54-64) becomes `["openid", "profile", "email", "pek.sch.bme.hu:profile", SCHACC_CLAIM, AD_GROUPS_SCOPE, "offline_access"]`. The scope is always requested, even when the list is empty.
  - Override `is_login_allowed(self, userinfo_json, allowed_ad_groups) -> bool`:
    1. Empty `allowed_ad_groups` → `True` (D1).
    2. The claim is missing, not a `list`, or contains any non-`str` item → `False` (fail closed, D9).
    3. Otherwise, build `{g.strip().casefold() for g in claim}`. This set-based match handles duplicates (R2).
    4. Return `any(name.strip().casefold() in that_set for name in allowed_ad_groups)` (D2).
  - It does not log. Logging happens in the service (D10).
  - Never read the `roles` claim.
- `AuthenticationService` (`authentication/services/authentication_service.py`). `BaseAuthenticationService` is unchanged; only private additions:
  - Module constant `SSO_GROUP_NOT_ALLOWED_ERROR = "sso_group_not_allowed"`.
  - New `_build_auth_error_redirect(self, error: str, *, mobile: bool, redirect_uri: str | None, request_id: str) -> RedirectResponse`:
    - Uses the same base-URL resolution as `_build_auth_redirect` (94-132): mobile → `redirect_uri or frontend_config.mobile_auth_callback`, with the same scheme check; web → `frontend_config.auth_callback`, with the same empty-check.
    - Keeps any existing query params and adds `error=<error>`.
    - Returns a **302**, sets **no cookies** and adds **no tokens**.
    - Move the shared base/scheme/query-merge code into one private helper used by both builders; don't copy it.
    - The success path must stay byte-identical: web `Location == frontend_config.auth_callback` (pinned by `test_browser_flow_sets_cookies_and_redirects`), cookies unchanged.
  - In `oauth_callback`, inside the existing `try`, right after `oauth_user_data = provider.build_user_payload(...)` (178) and before `get_or_create_oauth_user` (180):
    ```python
    if not provider.is_login_allowed(userinfo_json, system_setting.sso_allowed_ad_groups):
        logger.warning(f"[{request_id}][auth/callback]: Login rejected by the AD group restriction provider={provider_name} sub={oauth_user_data.sub}")
        return self._build_auth_error_redirect(SSO_GROUP_NOT_ALLOWED_ERROR, mobile=bool(state_data.get("mobile", False)), redirect_uri=state_data.get("redirect_uri"), request_id=request_id)
    ```
    - A rejection never reaches `get_or_create_oauth_user`, `set_default_role_for_user` or `post_process_userinfo` (no PÉK sync).
    - There is no admin bypass (D4): the check runs before any user lookup.
    - The warning carries only request_id, provider key and `sub`: no tokens, code or userinfo (D10).
    - The existing `logger.debug(... userinfo_json)` at 177 is out of scope. Leave it, and don't copy it.
  - `refresh_access_token` and `login_user` are unchanged (D7, R13).

### Errors — status · detail · when
- **422** · pydantic validation body (`Value error, AD group names must be at most 200 characters` / `Value error, At most 100 AD group names are allowed` / list or string type errors) · `PATCH /api/v1/admin/settings` with an over-long name, more than 100 names after normalization, or a non-list value or non-string item.
- **302** (not an error status) · `Location: <frontend_auth_callback>?error=sso_group_not_allowed` (web) or `<state redirect_uri | frontend_mobile_auth_callback>?error=sso_group_not_allowed` (mobile); no `Set-Cookie`, no tokens.
  - When: `GET /api/v1/auth/callback`, the provider is AuthSCH, `sso_allowed_ad_groups` is non-empty, and the groups claim is missing, malformed or has no match.
- Reused unchanged by the error redirect:
  - **400** · `Invalid redirect URI scheme` · mobile outside debug with a scheme ≠ `frontend_mobile_auth_scheme`.
  - **500** · `Redirect route incorrect! Contact the site administrator.` · web with an empty `frontend_auth_callback`.
- Unchanged and out of scope (D5):
  - 403 `SSO login is disabled`
  - 400 `Invalid or expired state token`
  - 400 email-missing / `Email is not verified by OAuth provider`. This still fires **before** the group check.
  - registration-disabled 403 and 409 from `get_or_create_oauth_user`
  - 401 `Authentication failed`
- No new service-raised `HTTPException` in settings.

### Endpoints
- `app/modules/settings/api/v1/admin_settings_router.py`: `GET ""` (20-30) and `PATCH ""` (33-44) under `/api/v1/admin/settings`.
  - Both use `RequireScope(Scopes.SETTINGS, Permissions.ADMIN_MANAGE)` with `response_model=SystemSettingBrief`; PATCH body is `SystemSettingUpdate`.
  - The router code is unchanged; only the schemas change.
  - Not `OWN_*`, so no ownership check.
  - It is an `AuditedAPIRouter`, so a PATCH changing the list is audited automatically (R8).
- `app/modules/authentication/api/v1/auth_router.py`: `GET /callback` (95-103) under `/api/v1/auth`.
  - Public, no `RequireScope`. The router code is unchanged.
  - Behaviour change: it may answer with the error redirect described in Errors.
- No new endpoint (D6). `/health` stays as it is: `sso_enabled` and `local_auth_enabled` are enough for the frontend's SSO-only auto-redirect.
- Note (D8, out of scope): `GET /api/v1/auth/{provider}/login` (`providers/router.py:38-76`) does not check `sso_enabled`. It stays that way.

### Migration
- `app/db/migrations/versions/0023_sso_allowed_ad_groups.py`, `revision='0023'`, `down_revision='0022'`. `0022_terms_of_service.py` is the current head (verified).
- `upgrade()` adds column `system_settings.sso_allowed_ad_groups`:
  - `sa.Column('sso_allowed_ad_groups', sa.JSON(), server_default='[]', nullable=False)`. This is the `sa.JSON` precedent of `0018` / `users.preferences` and `audit_logs.payload`; the repo has no ARRAY or JSONB.
  - The existing singleton row is filled with `[]` by the server default, so no backfill is needed.
- It also adds check constraint `ck_system_settings_sso_allowed_ad_groups_is_array`: `json_typeof(sso_allowed_ad_groups) = 'array'`.
  - This mirrors the schema's list type (backend-migrations skill), so even manual SQL can't store a non-array that the matcher would then see.
  - The ≤100 / ≤200 limits stay API-side, because a CHECK cannot look inside the array elements.
- `downgrade()`: drop the constraint, then the column.
- Model (`app/modules/settings/models.py:21-54`):
  - `sso_allowed_ad_groups: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list, server_default="[]")`.
  - Add the same `CheckConstraint` (same name) to `__table_args__`.
  - Tests build the schema with `create_all`, so the model must carry the constraint itself.
- No seed change. `tests/conftest.py` already imports `app.modules.settings.models` (line 50), so it needs no change.

### Docs — file → what changes (stage)
- `docs/db-schema.md` (S1):
  - `SystemSetting` ER block (145-156): add `json sso_allowed_ad_groups "default: [], AuthSCH login csak ezen AD-csoportok tagjainak; [] = nincs korlátozás; CHECK JSON tömb"`.
  - New "Megjegyzések" bullet: `0023` migráció, the meaning, matching that ignores case and whitespace, and break-glass pointer to deployment.md.
- `docs/technical/full-architectures.md` §11 (S2): Model bullet (883) adds `sso_allowed_ad_groups` (JSON list, NOT NULL `[]`, CHECK array). Services bullet: `update_system_settings` passes the list through, and `SystemSettingUpdate` trims and dedupes it (422 over 100 names / 200 chars). The mermaid diagram is unchanged (no new class or dependency).
- `docs/spec.md:63` (S2): the Rendszergazda settings bullet adds "az AuthSCH-bejelentkezésre jogosult címtár- (AD-) csoportok listája".
- `docs/technical/full-architectures.md` §2 (S3):
  - Providers bullet (422): new `BaseAuthProvider.is_login_allowed` hook (default allowed); `AuthSchProvider` requests `directory.sch.bme.hu:groups` and checks `directory.sch.bme.hu:groups/v1` against `sso_allowed_ad_groups`; the claim missing or malformed rejects.
  - `oauth_callback` runs the check after `build_user_payload` and before any user write. On rejection it 302-redirects with `error=sso_group_not_allowed`, with no cookies, tokens, user write, default role or PÉK sync.
  - Mermaid and endpoint table unchanged.
- `docs/technical/auth-users-authorization-call-graph.md` (S3): add node `PV_allowed[is_login_allowed]` to the `PV` subgraph (47-52) and the edge `AS_callback --> PV_allowed` (between 127 and 128). The Notes (172-173) gain the AD-group rejection redirect, and that refresh does not re-check it.
- `docs/permissions.md:72` (S3): change the `/auth/callback` row to `public (AuthSCH: 302 to the frontend with error=sso_group_not_allowed when the AD-group list is set and the user is in none of the groups)`. Settings rows 188-189 are unchanged.
- `docs/configuration.md` (S3):
  - `authsch_*` row (24): the AuthSCH app must also be allowed the `directory.sch.bme.hu:groups` scope at https://auth.sch.bme.hu/console, since the backend always requests it. The AD-group restriction is not an env var; it is `system_settings.sso_allowed_ad_groups` (`PATCH /api/v1/admin/settings`).
  - `frontend_auth_callback` / `frontend_mobile_auth_callback` rows (16-17): these are also the targets of the `?error=sso_group_not_allowed` redirect.
- `docs/deployment.md` "Hibaelhárítás" (S3): new bullet "senki nem tud AuthSCH-val belépni / `error=sso_group_not_allowed`". It covers:
  - Check the scope prerequisite.
  - Break-glass: `UPDATE system_settings SET sso_allowed_ad_groups = '[]' WHERE id = 1;` (e.g. via `docker compose exec db psql …`). Alternatively, log in locally as an admin if `local_auth_enabled`.
  - The restriction applies from the next login; existing sessions stay valid until their refresh token expires (`jwt_refresh_token_expire_days`).
- `docs/spec.md` "Bejelentkezés" / "AuthSCH bejelentkezés" (11-20, S3), new bullet:
  - The rendszergazda can limit AuthSCH login to members of listed Schönherz directory (AD) groups; matching ignores case; empty list = everyone.
  - Local login and Google are not affected.
  - It applies from the next login.
- Skills:
  - `.claude/skills/backend-settings/SKILL.md`:
    - Table line: S1.
    - Business rule (validation, `None` vs `[]`) and gotcha (JSON column: assign a new list): S2.
    - "read by `authentication`" line now includes `sso_allowed_ad_groups`: S3.
  - `.claude/skills/backend-authentication/SKILL.md` (S3):
    - Business rule "AD-group restriction".
    - The `AuthSchProvider` scope line.
    - Gotcha: a new provider hook called from `oauth_callback` must be added to `TestOauthCallback._provider()` explicitly.
- Not updated:
  - `docs/technical/project-layer-class-diagram.puml`: no new class or dependency.
  - `docs/thesis/er-diagram.md`: a simplified thesis snapshot that already omits the `terms_*` columns.
  - `docs/notifications.md`, `README.md`: no mention of the callback or settings fields.

## Rule → test map
Layers: repository = real Postgres; service / provider = mocked unit tests; endpoint = `auth_client`.
- [ ] R1: a non-empty list restricts AuthSCH login to users with at least one listed group ("any of"):
  - `TestAuthSchProvider::test_is_login_allowed_when_a_claim_group_matches` (provider, `tests/authentication/test_providers.py`)
  - `TestAuthSchProvider::test_is_login_rejected_when_no_claim_group_matches` (provider)
  - `TestOauthCallback::test_passes_configured_ad_groups_to_provider_hook` (service, `tests/authentication/test_service.py`): asserts `provider.is_login_allowed.assert_called_once_with(userinfo, ["SCHAccounts"])`
- [ ] R2: the claim may contain duplicates, so matching is set-based → `TestAuthSchProvider::test_is_login_allowed_with_duplicate_claim_entries` (provider; synthetic data, e.g. the same name twice; do not load the real `docs/technical/*_userinfo.json`)
- [ ] R3: AuthSCH requests `directory.sch.bme.hu:groups` → `TestAuthSchProvider::test_scopes_request_directory_groups` (provider; `AD_GROUPS_SCOPE in scopes`, `"offline_access"` still present, `AD_GROUPS_CLAIM == "directory.sch.bme.hu:groups/v1"`). The existing scope tests (89-93, 138-142) only check membership and stay as they are.
- [ ] R4 (also D4): a rejected login creates or updates no user, assigns no role, runs no PÉK sync and sets no cookie → `TestOauthCallback::test_ad_group_rejection_redirects_browser_with_error_and_persists_nothing` (service). It asserts:
  - `get_or_create_oauth_user`, `set_default_role_for_user` and `post_process_userinfo` are not awaited
  - no `set-cookie` header
  - no `access_token` in the Location
- [ ] R5: the email checks still win; the group check runs after `build_user_payload` → `TestOauthCallback::test_unverified_email_is_rejected_before_ad_group_check` (service; `build_user_payload.side_effect = HTTPException(400, ...)` → 400, `is_login_allowed` not called)
- [ ] R6 (also D5): the rejection is a redirect, never JSON:
  - Web → `test_ad_group_rejection_redirects_browser_with_error_and_persists_nothing` (service; 302, `Location` = `frontend_config.auth_callback` with query `{"error": ["sso_group_not_allowed"]}`)
  - Mobile with `redirect_uri` → `test_ad_group_rejection_redirects_mobile_deep_link_with_error` (service; state `{"provider": "authsch", "mobile": True, "redirect_uri": "kasszasch://callback"}`, Location starts with `kasszasch://callback`, `parse_qs(urlparse(loc).query) == {"error": ["sso_group_not_allowed"]}`, no `access_token` / `refresh_token`)
  - Mobile without `redirect_uri` → `test_ad_group_rejection_mobile_without_redirect_uri_uses_default_deep_link` (service; `urlparse(loc).scheme == frontend_config.mobile_auth_scheme` plus the `error` param. Assert by parsing, not by an exact string; see the handoff note on the `//`.)
  - Mobile with a wrong scheme outside debug → `test_ad_group_rejection_mobile_rejects_wrong_scheme_outside_debug` (service; 400)
  - Success paths unchanged: the existing `test_browser_flow_sets_cookies_and_redirects` and `test_mobile_flow_redirects_with_tokens_in_query` must pass unmodified. Only `_provider()` (119-124) gains `provider.is_login_allowed = MagicMock(return_value=True)`.
- [ ] R7 (also D10): no audit row; one warning with request_id, provider and `sub` only → `TestOauthCallback::test_ad_group_rejection_logs_warning_without_payload` (service).
  - Use the loguru sink pattern from `tests/notifications/test_service.py:374` at **`level="WARNING"`**. The existing DEBUG line 177 logs the userinfo.
  - Assert that exactly one message contains `provider=authsch` and `sub=provider-user-id`, and that none contains the group names or the code `abc`.
  - The audit route only logs 2xx/3xx with an access token, so there is no audit row; there is no code path to test for it.
- [ ] R8: the admin PATCH is audited automatically (`AuditedAPIRouter`) → no new test (existing router behaviour, router unchanged)
- [ ] R9: setting validation (trim, drop blanks, case-insensitive dedupe keeping first spelling and order, ≤200 chars, ≤100 names → 422) → `TestAdminSystemSettings` in `tests/settings/test_endpoints.py`, following the module's own `test_put_returns_200_with_published_terms` / `test_put_blank_content_returns_422` precedent:
  - `test_patch_normalizes_sso_allowed_ad_groups` (endpoint; `["  SCHAccounts ", "", "schaccounts", "Domain Users", "   "]` → service receives `["SCHAccounts", "Domain Users"]`)
  - `test_patch_rejects_ad_group_name_over_200_chars` (endpoint; 201 chars → 422 and service not awaited; exactly 200 → 200)
  - `test_patch_rejects_more_than_100_ad_groups` (endpoint; 101 distinct → 422; 100 distinct + 1 case-duplicate → 200)
  - `test_patch_rejects_non_string_ad_group` (endpoint; `[1]` → 422)
- [ ] R10: absent or null = unchanged, `[]` = clear:
  - `test_patch_without_ad_groups_passes_none` (endpoint)
  - `test_patch_empty_ad_groups_passes_empty_list` (endpoint)
  - `TestUpdateSystemSettings::test_passes_sso_allowed_ad_groups_to_repository` (service, `tests/settings/test_service.py`). Also update `test_updates_and_returns_brief` (52-69): its `assert_awaited_once_with` gains `sso_allowed_ad_groups=None`.
  - `TestUpdateSystemSetting::test_updates_sso_allowed_ad_groups`, `::test_none_leaves_sso_allowed_ad_groups_unchanged`, `::test_empty_list_clears_sso_allowed_ad_groups` (repository, `tests/settings/test_repository.py`)
- [ ] R12: the existing "SSO and local login cannot both be disabled" guard is unchanged; there is no lockout guard for the AD list → no new test (the existing `test_raises_400_when_disabling_*` tests stay green)
- [ ] R13: local e-mail/password login ignores the AD list → `TestLoginUser::test_local_login_ignores_ad_group_restriction` (service; setting with `sso_allowed_ad_groups=["SCHAccounts"]`, local login succeeds)
- [ ] R14 (D1): empty list = no restriction, even when the claim is absent → `TestAuthSchProvider::test_is_login_allowed_when_allowed_list_is_empty` (provider)
- [ ] R15 (D2): trim + `casefold()` on both sides → `TestAuthSchProvider::test_is_login_allowed_ignores_case_and_surrounding_whitespace` (provider; parametrized, including a configured `" schaccounts "` vs claim `"SCHAccounts"` and an accented pair such as `"KOLLÉGIUMI X"` vs `"Kollégiumi x"`)
- [ ] R16 (D3): Google is unaffected:
  - `TestGoogleProvider::test_is_login_allowed_ignores_ad_groups` (provider; `GoogleProvider().is_login_allowed({}, ["X"]) is True`)
  - `TestDefaultHooks::test_is_login_allowed_default_allows_everyone` (provider base, `tests/authentication/test_provider_base.py:87-97`)
- [ ] R17 (D9): fail closed → `TestAuthSchProvider::test_is_login_rejected_when_claim_missing_or_malformed` (provider; parametrized over: missing key, `None`, `"SCHAccounts"`, `{"SCHAccounts": True}`, `["SCHAccounts", 1]`)
- [ ] R18 (D7): checked at login only; refresh unchanged → no test (`refresh_access_token` never reads system settings); covered by docs and page help
- [ ] R19 (D6): no public exposure; `/health` unchanged → no new test (`HealthResponse` is untouched; existing `tests/test_main.py` covers it)
- [ ] DB: the column defaults to `[]` and only accepts a JSON array:
  - `TestGetSystemSetting::test_sso_allowed_ad_groups_defaults_to_empty_list` (repository)
  - `TestGetSystemSetting::test_rejects_non_array_sso_allowed_ad_groups` (repository; assign `{"a": "b"}` to the ORM row, `flush()` → `IntegrityError`)
- [ ] Mapper:
  - `TestFillSystemSettingBrief::test_populates_sso_allowed_ad_groups` (mapper, `tests/settings/test_mappers.py`)
  - `test_get_returns_sso_allowed_ad_groups` (endpoint)

## Stages
| stage | one concept | agents | files (≤ 10 code + test) | docs / skill | depends on | done |
|-------|-------------|--------|--------------------------|--------------|------------|------|
| S1 | `system_settings.sso_allowed_ad_groups` column (JSON list, NOT NULL default `[]`, CHECK array) | backend-database-engineer | app/modules/settings/models.py, app/db/migrations/versions/0023_sso_allowed_ad_groups.py, tests/settings/helpers.py, tests/settings/test_repository.py (4) | docs/db-schema.md; backend-settings (Table) | – | [x] |
| S2 | `sso_allowed_ad_groups` through `GET/PATCH /admin/settings` (schema + validator, repository param, service pass-through, mapper) | backend-engineer ∥ backend-test-engineer | app/modules/settings/domain/schemas.py, app/modules/settings/domain/interfaces.py, app/modules/settings/repositories/sqlalchemy_system_settings_repository.py, app/modules/settings/services/system_settings_service.py, app/modules/settings/mappers.py, tests/settings/test_repository.py, tests/settings/test_service.py, tests/settings/test_mappers.py, tests/settings/test_endpoints.py (9) | docs/technical/full-architectures.md §11, docs/spec.md:63; backend-settings (rules, gotcha) | S1 | [ ] |
| S3 | AuthSCH AD-group gate in `oauth_callback` (groups scope, `is_login_allowed` hook, error redirect) | backend-engineer ∥ backend-test-engineer | app/modules/authentication/providers/base.py, app/modules/authentication/providers/authsch_provider.py, app/modules/authentication/services/authentication_service.py, tests/authentication/test_provider_base.py, tests/authentication/test_providers.py, tests/authentication/test_service.py (6) | docs/technical/full-architectures.md §2, docs/technical/auth-users-authorization-call-graph.md, docs/permissions.md, docs/configuration.md, docs/deployment.md, docs/spec.md Bejelentkezés; backend-authentication, backend-settings (cross-module line) | S1, S2 (S2 only for the shared docs and skill files) | [ ] |
| SR | review | backend-reviewer | – | – | S3 | [ ] |

S1 (one agent): `tests/settings/helpers.py::make_system_setting_orm` gains `sso_allowed_ad_groups: list[str] | None = None`, which sets `mock.sso_allowed_ad_groups = [] if sso_allowed_ad_groups is None else list(sso_allowed_ad_groups)`. Avoid a mutable default.
- Every other test keeps its behaviour.
- From S1 on, `MagicMock(spec=SystemSetting)` would otherwise return a truthy `MagicMock` for the new attribute, which would break the S2 mapper and the S3 callback tests.
- S1 also writes the two DB tests (R "DB").

- S2-T1 backend-engineer → `schemas.py`, `interfaces.py`, `sqlalchemy_system_settings_repository.py`, `system_settings_service.py`, `mappers.py`, plus the S2 docs and skill.
- S2-T2 backend-test-engineer → `tests/settings/test_repository.py` (R10), `test_service.py` (R10, including the kwargs update in `test_updates_and_returns_brief`), `test_mappers.py` (Mapper; also extend `test_populates_all_fields_from_setting`), `test_endpoints.py` (R9, R10, Mapper GET).
- S3-T1 backend-engineer → `providers/base.py`, `providers/authsch_provider.py`, `services/authentication_service.py`, plus the S3 docs and skills.
- S3-T2 backend-test-engineer → `test_provider_base.py` (R16), `test_providers.py` (R1, R2, R3, R14–R17), `test_service.py` (R1 wiring, R4–R7, R13; plus `_provider()` gains `is_login_allowed`).

Hotspots: S1 writes `app/db/migrations/versions/` (database engineer only). No stage touches `app/api/v1/routers.py`, `tests/conftest.py` (settings models already registered at line 50), seed, `scopes.py`/`permissions.py` or `pyproject.toml`/`uv.lock`. Every stage must end with `uv run ruff check app/ tests/` and `uv run pytest` green.

## Frontend handoff
- **Endpoints**: no new routes. `GET` and `PATCH /api/v1/admin/settings` change shape. `GET /api/v1/auth/callback` behaviour changes (see Errors). `/health` (`HealthResponse`) is unchanged and enough for the SSO-only auto-redirect (`sso_enabled && !local_auth_enabled`). The AD list is not public. Regenerate the client (`npm run gen-api`); `src/api/docs/SystemSettingBrief.md` / `SystemSettingUpdate.md` change.
- **Schemas**:
  - `SystemSettingBrief.sso_allowed_ad_groups: string[]`. Always present in responses; `[]` = no restriction. The generated type may mark it optional because of the default.
  - `SystemSettingUpdate.sso_allowed_ad_groups?: string[] | null`. Absent or null = unchanged; `[]` = remove the restriction.
  - The server trims names, drops blanks and removes case-insensitive duplicates (keeping the first spelling and order). Show the returned list after save.
- **Scope/permission**: `settings · admin_manage`, unchanged. No new capability.
- **Errors**:
  - `PATCH /admin/settings` → **422** when a name is over 200 characters (after trimming), there are more than 100 names (after normalization), or an item is not a string.
  - The AuthSCH callback rejection is a **302**, not JSON:
    - **Web** lands on `<frontend_auth_callback>?error=sso_group_not_allowed`, i.e. the frontend root `/?error=sso_group_not_allowed` with today's config. There are no cookies, so the user is still logged out.
    - **Native** lands on the same deep link the token redirect uses: the `redirect_uri` the app passed to `/auth/{provider}/login?mobile=true`, else `frontend_mobile_auth_callback` (default `kasszasch://`). It carries `error=sso_group_not_allowed` instead of `access_token`/`refresh_token`; any existing query params are kept.
    - Read the `error` query param; do not string-match the whole URL. For the empty-authority default `kasszasch://`, Python's URL rebuild may drop the `//` (`kasszasch:?error=…`), exactly as it does for today's token redirect.
  - The error code string is fixed: `sso_group_not_allowed`. Other callback failures are unchanged.
  - **Important**: the SSO-only auto-redirect must not fire while `error=sso_group_not_allowed` is in the URL. AuthSCH can sign the user in silently, so an auto-redirect would loop: callback → reject → `/` → AuthSCH → callback.
- **User-visible rules (page help ⓘ)**: describe what the page can do.
  - Admins can limit AuthSCH login to members of at least one listed Schönherz directory (AD) group.
  - Empty list = everyone with AuthSCH can log in.
  - Group names are matched ignoring upper/lower case and surrounding spaces.
  - Local (e-mail + password) login and Google login are not affected.
  - The list takes effect at the next login. Users already logged in stay logged in until their session (refresh token) expires; the default is 7 days.
  - Lockout warning on the field: if the list excludes every admin and local login is off, nobody can fix it from the UI. Ops then needs the break-glass SQL in `docs/deployment.md`.
  - The admin settings page help lives in `kasszasch/src/features/admin/lib/help/adminSettingsHelp.ts` (frontend research). The login page has no ⓘ help, so the auto-redirect and rejection rules are described there.
- **Suggested capability flags**: none new. Reuse the existing admin-settings gate (`settings · admin_manage`). The login page needs an `sso_group_not_allowed` error message on web and native.

## Open questions
1. **AuthSCH scope prerequisite (ops, blocks deploying S3).** The AuthSCH app registration at https://auth.sch.bme.hu/console must be allowed the `directory.sch.bme.hu:groups` scope before S3 is deployed, because the backend requests it on every AuthSCH login, even with an empty list.
   - Who does this, and has it been confirmed for both dev and prod registrations?
   - We don't know how AuthSCH treats a requested scope the app isn't allowed. If it rejects the authorize request, every AuthSCH login breaks after S3 even with `[]`. If it silently omits the claim, only a non-empty list locks everyone out (fail closed, D9).
   - The plan documents the prerequisite in `docs/configuration.md` and `docs/deployment.md`. It does not make the scope conditional; that would need a settings read in `/auth/{provider}/login`, which is out of scope.
2. **Rejection log has no reason (D10).** The warning carries only request_id, provider and `sub`. Ops cannot tell "claim missing (scope not granted)" apart from "not a member of any listed group" without turning on DEBUG logs, and DEBUG would log the full userinfo via the existing line 177. Should the warning add a non-sensitive `reason=claim_missing|no_match`? The plan follows D10 as written until this is decided.
