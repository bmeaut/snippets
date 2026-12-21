# Prompt Log

This file records the prompts used while developing this project.

Some earlier session history was not available in the local store, so the
reconstructed prompts below are based on the actual refactors and repo notes in
this workspace.

## Captured Prompts

- Fix the SQLAlchemy MissingGreenlet error when creating a user-transfer transaction.
- Fix circular import issues between authentication and authorization modules by moving RequireScope dependency to a separate module and adjusting imports accordingly.
- Pylint: at authorization/__init__.py 15 line: Undefined variable name 'RequireScope' in __all__
- refactor the role create and update endpoints where the scopes list should be ScopePermission schema instead of : seperated scope and permission. Refactor this on every endpoint related tho this.
- deleting roles and should be soft deleted.
- Based on other module repository and service interfaces add interface functions to the items module too.
- Refactor the authentication provider layer so provider-specific OAuth logic lives in BaseAuthProvider instead of the service layer.
- Update the OAuth callback flow to call provider methods directly instead of passing provider logic through the auth service.
- Refactor the project to a modular monolith layout with domain/interfaces.py, domain/schemas.py, repositories/, services/, dependencies.py, and api/ in each module.
- Keep the authentication service and provider refactor backward compatible while preserving legacy wrapper entrypoints.
- Avoid importing authorization permissions or scopes at authentication module import time to prevent circular imports.
- Refactor the authentication service: keep only public API methods used by the router, make internal helpers private, eliminate JWT wrapper functions, and remove code duplication.
- Move authorization constants and enums into import-safe modules so role services can depend on them without loading FastAPI dependencies.
- Refactor role create and update endpoints so scopes use the ScopePermission schema instead of colon-separated strings.
- Make role deletion soft delete instead of hard delete.
- Add the missing repository and service interface methods to the items module, following the patterns used by other modules.
- Wire item repository and service implementations so the new interfaces are actually usable by the module.
- Update the item module to support list, get, create, update, and soft delete operations for items.
- Fix AttributeError: Accept group_id as an explicit parameter in create_item and update_group_item service methods (and update router calls), as it was removed from ItemCreate.
- Fix 404 Validation: Raise a 404 Not Found HTTP exception instead of returning None in get_group_item_by_id to avoid FastAPI response validation failures.
- Fix Timezones: Replace datetime.datetime.now() with datetime.datetime.now(datetime.timezone.utc) for all soft-delete timestamps.
- Fix IDOR Vulnerability: Update the get, update, and delete service/repository methods to verify that the item actually belongs to the requested group (item.group_id == group_id) before proceeding.
- Modify all module services so the admin related business logic is in a seperate Admin service class than the basic service class so it can be seperatly injected into the admin endpoints. use the items service as an example.
- Implement value (id) validations if they exist and are valid in admin service functions as well.
- a repository should not reach out to a service only database objects. so pleace refactor the authorazitation service and repository, and if not needed then repove files/objects to keep the clean decopled service and repository layer architecture.
- Accessing the Role db model should be done in the Role repository and used by the role services. so the Group membership only user the group membership repository which sohuld only refer to the GroupUserRole model which is in that module. Please refactor the Groups, meberships and roles moduels, services and repositories, that they seperate logic by OOP principals and inject them to the classes where they are needed.
- make it so if the user only has groups:own_read permission, then it returns with GroupItems schema, if it has groups:read permission then returns the whole GroupDetails schema. modify schema  also in the mappers and where it needed
- create unit tests for the users module: repository, service and endpoints. Test for happy path, and incorrect values as well and cover all edge cases. use a test database for running tests, not the real one given in the .env file.
- refactor the authentication post userinfo processing. After the users loggs in and the provider post processing is called, it sohuld create the group and it should be incative to all users even tho if they are a member of that group. If the group executive loggs in and the group is not yet created, it should get it as an inactive group and it should request creating the group to the system admins. And if the system admin approves the creation of the group then it becomes active, and the system admin can also reject the workflow. And the system admin can also update the active status of that group all this via the /admin/group POST, PATCH, DELETE endpoints. The basic user should only get the active groups in the /groups request and only get the group in the /groups/id request if the group is active, else exception. If a user is a group admin (executive in that group) should be able to request the creation of the group. Altough the group is created in the db on login it can only become active via the system admin interaction.
- Modify the users api to only return groups which are active or the user is group admin in them like i described before. Also implement in the admin groups andpoint and modfy them to POST: approve, PATCH, endit, DELETE: deny the request of a group creation. and create or modify endpoint on the users side to resuest group creation, also rename methods to make sense to the new functionality.
- Add unit tests for the whole project, including all modules, services, repositories, and endpoints. Ensure tests cover happy paths, edge cases, and incorrect values. Use a separate test database for running tests instead of the production database specified in the .env file.
- Run the full pytest suite and update failing outdated test cases to match the new service code.
- based on the existing modules, services, repositories, domains, interfaces and schemas, create the icons crud operations in the groups and extends the item mappers and every connected modules to include the new icons data. Make the icon file storage with seeweedfs.
- Add a max file size handeling when uploading icons, and add a configuration variable for it.
- add icon checking into the items module. add the icons repository as depepncy in the item service constructor like in other services, and fix the todo-s and the checks.
- improve and modify the unit tests in relation to icons and items based on the new response schema and functionality.
- Based on other modules, implement the tags module endpoints, business logic of crud operations, and the repository for accessing the database. dont implement admin endpoints and functionality for this module.
- transactions are currently managed by the repository classes and inside the db modification function. This breaks transactional integrity when multiple operations are performed in a single request, prevents proper error handling at the service layer, and conflicts with FastAPI's typical session lifecycle management. Remove commit/rollback calls from the repository and let the service layer or a transaction manager handle them.
- Handle race conditions during resource creation
- normalize input string names on resource creation / update
- add unit tests to tags module
- make it so that you can not set a child element to itself and check this circular parent child connections. also dont allow if item1 containts item2 and items2 contains item1 cause its cursed. make restrcitions like this and other checks to make the parent child compositions meaningful.
- fix that inconsistent state, so that if the user deletes the item which is a child of other items, then do not allow to delete that item
- try to check every problem that may occure with composed items and create tests for it too.
- Implement the transactions module functionality, services and repository like in the other modules. make seperate repository for the Orderitems and create the repository for the entries as well cause they are needed. read the db schema and make the transactiosn module complete. Implement the checking of which type os transaction is created by the request schema and set that type in the db field. Look out for any bugs and handle edge cases and resource checking.
- Entries does not need seperate endpoints, they are created as composite elements of the transaction. crud operations should be added in the order items
- users should have a balance in every group they are a member of. the balance of the user is calculated by summing the entries connected to the user. The UserMembershipBrief is almost the same as GroupMmebershipBrief in the groups module. implement groups specific balance calculations in them to display the balance in the groups on the group members endpoint and on the users/me too.
- implement the mappers for group specific scopes in the user membership and the global scopes list as well which will be the list of highest scope : permissions pairs the user have globally / locally in a group. add thies fields in the group member brief schema as well in the groups module.
- modify the tests accourding to the schema changes in groups and users modules
- create unit tests for the rest of the functionality inside the test service, repository and endpoints
- implement item stock handeling in the items repository. if the stock is > 0 then reduce by delta. if 0 then throw exception that it is out of stock. if -1 then infinity is avalible and dont change stock. if -2 its inactive and can not be purchased, if -3 its archived, can not be purchased eaither. use the enum in the item models.
- update the user module related tests.
- Create instruction files in both the backend and frontend repositories to record all future prompts automatically in the prompts log files.
- Create unit tests and integration tests for the audit logging module, including repositories, services, and API endpoints.
- Create a floating devtool menu on the top right corner that is shown if the env var DEV is set true, otherwise hidden. Add a popup menu item button that calls the auth token endpoint and copies the access token string to the clipboard.
- Create an Audit Router Logger dependency (`AuditLogRoute` APIRoute override + `AuditedAPIRouter`) that logs every action into the audit log database if it was successful.
- Fix F821 in audit log service tests by importing MagicMock in tests/audit_logs/test_service.py.
- Remove the ProvidedUser table usage, merge its fields into Users, and refactor auth flow/functions without adding a migration.
- Design or implement the Authentication and User management flows: Admin user creation (POST /users), local login (POST /auth/login), user self password change (POST /users/me/change-password), and admin password rotation (POST /users/{user_id}/rotate-password) with specified permissions and service responsibilities.
- Rename and separate OAuth user upsert, administrator user creation, and remove the public registration flow while consolidating shared user-service logic.
- Move administrator user creation and password rotation from the own-user service/router into the admin users service/router.
- Assign the DEFAULT_USER role when creating a user.
- Redirect local login like OAuth callback, returning mobile JWTs or browser cookies based on the client.
- Add tests for local administrator user creation, password provisioning, rotation, and audit logging.
- Add the check_and_rehash function to the password hashing logic.
- Diagnose and fix local user login returning 401 during password verification.
- Refactor local authentication to return state-aware web cookies or Expo mobile tokens through the login redirect, with production-grade security handling.
- Invalidate all frontend React Query caches after successful AuthSCH or local login.
- Audit and fix global administrator and group-level user-role contracts, signatures, and assignment behavior.
- Fix FastAPI refresh-test collection failure caused by a mixed response annotation and remove the deprecated Pydantic `Field` whitespace option.
- Run the backend test suite, fix authentication endpoint response handling for web and mobile clients, and repair resulting test failures.
- Move active-membership and group-admin checks from the groups repository into the memberships module.
- Implement pending own-user group top-up requests and completed status for immediate transactions.
- Update the transaction status migration to preserve the existing column and migrate old statuses to completed.
- Return only UserBrief data from group-member listing for GROUPS:OWN_READ users.