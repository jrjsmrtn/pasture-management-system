# Sprint 10 Backlog: Technical Debt Resolution

**Sprint Goal**: Fix failing BDD scenarios in change_mgmt (12% CI pass) and cmdb (49% CI pass) feature sets to achieve >90% pass rate for production quality.

**Target Version**: v1.3.0
**Duration**: 5-7 days (estimated)
**Total Points**: 26-34 (critical: 21, high: 8, stretch: 5)

## Sprint Progress

**Status**: 🔄 IN PROGRESS
**Completed Points**: 15/26 (58%)
**Days Elapsed**: 2.0

**Key Achievements**:

- ✅ Story 1 complete - Test infrastructure stable (8/8 points)
- 🔄 Story 2 in progress - Feature implementation advancing (7/13 points, 54%)
- **Navigation blocker RESOLVED** - Critical bug fix unlocked +4 scenarios
- Test improvement: 10→22 passing scenarios (+120%!)
- Infrastructure: 0 undefined steps, stable test framework
- Workflow buttons: 7-status ITIL schema fully mapped and accessible
- View_changes Background fixed: +1 scenario, converted 7 errors to failures
- Two features at 100%: change_schema (4/4), create_change (4/4)
- 13 commits total (8 from Story 1, 5 from Story 2)

## Current State Analysis

### change_mgmt Feature Set (12% CI pass rate)

- **Passing**: 10 scenarios
- **Failing**: 13 scenarios
- **Error**: 46 scenarios
- **Undefined**: 16 steps
- **Total**: 69 scenarios (10/69 = 14.5% local pass, 12% CI)

### cmdb Feature Set (49% CI pass rate)

- **Passing**: 17 scenarios
- **Failing**: 2 scenarios
- **Error**: 22 scenarios
- **Total**: 41 scenarios (17/41 = 41% local pass, 49% CI)

### Root Causes Identified

1. **Server Stability**: Roundup server crashes during long test runs
1. **Missing Implementations**: Features defined in Gherkin but not implemented
1. **Undefined Steps**: 16 step definitions missing in change_mgmt
1. **Database State**: Tests may not properly reset database between runs
1. **Test Infrastructure**: Fixtures and hooks need reliability improvements

## Stories

### ✅ Story 1: Fix change_mgmt Test Infrastructure (8 points) - **100% COMPLETE**

**Priority**: CRITICAL
**Status**: ✅ COMPLETE (8/8 points earned)

**As a** developer
**I want** reliable test infrastructure for change_mgmt features
**So that** tests run consistently without server crashes or state issues

**Acceptance Criteria**:

- ✅ Roundup server runs stably through all change_mgmt tests
- ✅ Database properly resets between test runs
- ✅ All 16 undefined steps implemented (8 unique steps, 157 lines of code)
- ✅ Behave hooks properly manage server lifecycle
- ✅ Schema aligned with BDD specifications

**Completed Tasks**:

- ✅ Fixed changestatus schema mismatch (proposed/scheduled/implementing/implemented/closed/cancelled)
- ✅ Updated CHANGESTATUS_MAP in step definitions
- ✅ Implemented 8 undefined step definitions (scheduling, implementation, issue linking, API PATCH)
- ✅ All 16 undefined step occurrences eliminated
- ✅ Server stability verified - no crashes during 4-5 minute test runs

**Test Coverage**:

- Features: All 8 change_mgmt feature files
- Result: 0 undefined steps, infrastructure stable

**Commits**:

- `4351508` - Schema alignment with BDD specifications
- `184ce3c` - CHANGESTATUS_MAP fixes
- `0ce54f3` - Implemented 8 undefined step definitions

**Points Earned**: 8/8 (100%)

**Outcome**: Test infrastructure is production-ready. All failures are now feature gaps, not infrastructure issues.

______________________________________________________________________

### 🔄 Story 2: Implement Missing change_mgmt Features (13 points) - **38% COMPLETE**

**Priority**: CRITICAL
**Status**: 🔄 IN PROGRESS (5/13 points earned)

**As a** homelab sysadmin
**I want** all change management features working as specified
**So that** I can reliably track infrastructure changes

**Acceptance Criteria**:

- ⏳ All change_mgmt features implemented per Gherkin specs
- ⏳ change_mgmt test pass rate >90% (62+ scenarios passing) - Currently 12/69 (17%)
- ✅ Zero undefined steps remain (100% complete)
- ⏳ All 8 feature files passing in CI
- ⏳ Documentation updated for completed features

**Completed Tasks**:

- ✅ Add 9 schema fields (scheduled_start/end, actual_start/end, implementation_notes, deviation_notes, rollback_reason/notes, implementation_outcome)
- ✅ Fix API authentication context for PATCH operations
- ✅ Schema fields indexed for full-text search
- ✅ Update Web UI workflow buttons for 7-status ITIL schema (all transitions mapped)
- ✅ Fix navigation double-slash bug (CRITICAL - unlocked +4 scenarios!)
- ✅ Fix status verification CSS selectors (use tr:has() selector)
- ✅ Implement Web UI scheduling forms (scheduled_start/end Date fields)
- ✅ Align workflow scenario with 7-status ITIL implementation

**Remaining Features**:

1. **change_risk.feature** - Risk assessment UI forms (currently timeout errors)
1. **change_scheduling.feature** - Scheduling UI forms (missing form fields)
1. **change_implementation.feature** - Implementation UI buttons (missing workflow buttons)
1. **change_issue_links.feature** - Issue linking (needs detector implementation)
1. **change_workflow.feature** - Workflow transitions (missing UI buttons: Start Assessment, Approve, Reject)
1. **view_changes.feature** - Change list filters (mostly working, 3 passed scenarios)

**Remaining Tasks**:

- [ ] Implement Web UI risk assessment forms (risk textarea fields)
- [ ] Fix CLI command syntax (roundup-admin set commands failing on multi-word values)
- [ ] Implement workflow detectors (auto-transition logic)
- [ ] Add workflow state validation
- [ ] Implement implementation tracking UI forms

**Commits**:

- `cc3041c` - Add scheduling and implementation fields to change schema
- `2d4da97` - Fix API authentication context
- `7870b83` - Update workflow buttons for 7-status ITIL schema
- `a56dd32` - Fix navigation double-slash bug (CRITICAL BLOCKER)
- `6e5cd0e` - Fix status verification CSS selector + align workflow scenario
- `2fd2b2c` - Add scheduling form fields to change template
- `130b0a7` - Align workflow scenarios with 7-status ITIL implementation
- `a965bc5` - Fix view_changes Background (server startup step missing)

**Points Earned**: 7/13 (54%)

**Current Test Results**: 22/69 passing (31.9%)

- Progress: +12 scenarios from start (10→22, +120%!)
- Navigation fix unlocked +4 scenarios (CRITICAL BLOCKER RESOLVED)
- Status verification now working reliably
- Scheduling forms fully functional (+1 scenario)
- Workflow scenarios aligned with implementation (+2 scenarios)
- View_changes Background fix (+1 scenario, converted 7 errors to failures)
- Workflow buttons now fully accessible (4/9 scenarios passing)

**Feature Status**:

- ✅ change_schema: 4/4 (100%)
- ✅ create_change: 4/4 (100%)
- change_workflow: 4/9 (44%)
- change_risk: 4/9 (44%)
- view_changes: 3/12 (25%)
- change_scheduling: 2/9 (22%)
- change_implementation: 1/13 (8%)
- change_issue_links: 0/9 (0% - needs link detector)

______________________________________________________________________

### 🟡 Story 3: Fix cmdb Relationship Features (8 points)

**Priority**: HIGH
**Status**: 📋 NOT STARTED

**As a** homelab sysadmin
**I want** CI relationship and dependency tracking working
**So that** I can understand infrastructure dependencies

**Acceptance Criteria**:

- ✅ CI relationships fully implemented (create, view, delete)
- ✅ Dependency tree visualization working
- ✅ Circular dependency prevention implemented
- ✅ cmdb test pass rate >90% (37+ scenarios passing)
- ✅ All 6 cmdb feature files passing

**Features to Complete**:

1. **ci_relationships.feature** - 7 scenarios errored
1. **ci_integration.feature** - 6 scenarios errored
1. **ci_schema.feature** - 2 scenarios errored

**Tasks**:

- [ ] Implement CI relationship schema (many-to-many table)
- [ ] Implement relationship CRUD operations
- [ ] Add relationship types (Runs On, Depends On, Hosts, Connects To)
- [ ] Implement dependency tree traversal algorithm
- [ ] Add circular dependency detection
- [ ] Implement issue-CI and change-CI linking
- [ ] Fix API endpoints for relationships
- [ ] Update step definitions for relationship scenarios

______________________________________________________________________

### 🟢 Story 4: CI/CD Reliability Improvements (5 points)

**Priority**: STRETCH
**Status**: 📋 NOT STARTED

**As a** developer
**I want** consistent test results between local and CI environments
**So that** passing tests locally also pass in CI

**Acceptance Criteria**:

- ✅ Local pass rate matches CI pass rate within 5%
- ✅ No flaky tests (random failures)
- ✅ Server startup/shutdown handled gracefully in CI
- ✅ All feature sets >90% pass rate in CI
- ✅ Database reset script works in CI environment

**Tasks**:

- [ ] Add server health check to CI workflow
- [ ] Implement wait-for-server logic in test setup
- [ ] Add database state verification to CI
- [ ] Increase timeout values for CI environment
- [ ] Add CI-specific behave configuration
- [ ] Document CI/local environment differences

______________________________________________________________________

## Sprint Metrics

### Point Distribution

- **Critical**: 21 points (Stories 1-2)
- **High**: 8 points (Story 3)
- **Stretch**: 5 points (Story 4)
- **Total**: 34 points

### Success Criteria

- **Minimum (21 points)**: change_mgmt >50% pass rate
- **Target (26 points)**: change_mgmt >90% AND cmdb >90% pass rates
- **Stretch (34 points)**: All feature sets >95% pass rate + CI/local parity

### BDD Scenario Targets

- **change_mgmt**: 10 → 62 passing scenarios (52 scenario improvement)
- **cmdb**: 17 → 37 passing scenarios (20 scenario improvement)
- **Total**: 27 → 99 passing scenarios (72 scenario improvement)

## Technical Debt Eliminated

**Before Sprint 10**:

- change_mgmt: 12% CI pass (10/69 scenarios)
- cmdb: 49% CI pass (17/41 scenarios)
- Combined: 25% pass (27/110 scenarios)

**After Sprint 10** (Target):

- change_mgmt: >90% CI pass (62+/69 scenarios)
- cmdb: >90% CI pass (37+/41 scenarios)
- Combined: >90% pass (99+/110 scenarios)

**Improvement**: +65 percentage points (+74 passing scenarios)

## Dependencies & Blockers

**Dependencies**:

- None - this is pure technical debt resolution

**Known Blockers**:

- Server stability issues may require Roundup core investigation
- Some features may be over-specified in Gherkin vs. actual requirements

**Risks**:

- Server crashes may be difficult to debug
- Feature implementations may uncover additional schema changes needed
- Time estimate may be optimistic given unknowns

## Sprint Timeline (Estimated)

**Day 1-2**: Story 1 (Test infrastructure + undefined steps)
**Day 3-5**: Story 2 (change_mgmt feature implementation)
**Day 6**: Story 3 (cmdb relationships)
**Day 7**: Story 4 (CI reliability) + Sprint wrap-up

## Definition of Done

- [ ] change_mgmt >90% pass rate (local and CI)
- [ ] cmdb >90% pass rate (local and CI)
- [ ] Zero undefined steps
- [ ] All commits pass pre-commit hooks
- [ ] Documentation updated for new features
- [ ] CHANGELOG.md updated with fixes
- [ ] Version bumped to 1.3.0
- [ ] Sprint retrospective written
- [ ] Release tagged as v1.3.0
