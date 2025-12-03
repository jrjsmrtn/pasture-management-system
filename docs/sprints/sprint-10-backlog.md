# Sprint 10 Backlog: Technical Debt Resolution

**Sprint Goal**: Fix failing BDD scenarios in change_mgmt (12% CI pass) and cmdb (49% CI pass) feature sets to achieve >90% pass rate for production quality.

**Target Version**: v1.3.0
**Duration**: 5-7 days (estimated)
**Total Points**: 26-34 (critical: 21, high: 8, stretch: 5)

## Sprint Progress

**Status**: 🔄 IN PROGRESS
**Completed Points**: 0/26
**Days Elapsed**: 0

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

### 🔴 Story 1: Fix change_mgmt Test Infrastructure (8 points)

**Priority**: CRITICAL
**Status**: 📋 NOT STARTED

**As a** developer
**I want** reliable test infrastructure for change_mgmt features
**So that** tests run consistently without server crashes or state issues

**Acceptance Criteria**:

- ✅ Roundup server runs stably through all change_mgmt tests
- ✅ Database properly resets between test runs
- ✅ All 16 undefined steps implemented or scenarios refactored
- ✅ Behave hooks properly manage server lifecycle
- ✅ Test pass rate >50% (35+ scenarios passing)

**Tasks**:

- [ ] Investigate server crash root cause during long test runs
- [ ] Implement missing step definitions (16 undefined steps)
- [ ] Add server health checks to Behave hooks
- [ ] Implement database state validation between scenarios
- [ ] Add retry logic for flaky network connections
- [ ] Refactor scenarios with undefined steps if implementations don't exist

**Test Coverage**:

- Features: `change_schema.feature`, `create_change.feature`, `change_workflow.feature`
- 8 feature files total

______________________________________________________________________

### 🔴 Story 2: Implement Missing change_mgmt Features (13 points)

**Priority**: CRITICAL
**Status**: 📋 NOT STARTED

**As a** homelab sysadmin
**I want** all change management features working as specified
**So that** I can reliably track infrastructure changes

**Acceptance Criteria**:

- ✅ All change_mgmt features implemented per Gherkin specs
- ✅ change_mgmt test pass rate >90% (62+ scenarios passing)
- ✅ Zero undefined steps remain
- ✅ All 8 feature files passing in CI
- ✅ Documentation updated for completed features

**Features to Complete**:

1. **change_risk.feature** - Risk assessment functionality
1. **change_scheduling.feature** - Change scheduling system
1. **change_implementation.feature** - Implementation tracking
1. **change_issue_links.feature** - Issue-change relationships
1. **view_changes.feature** - Change list and filtering

**Tasks**:

- [ ] Implement change risk assessment (detectors + schema)
- [ ] Implement change scheduling (datetime fields + validation)
- [ ] Implement implementation tracking (notes, deviations, rollback)
- [ ] Implement issue-change linking (relationships table)
- [ ] Fix change list filtering and sorting
- [ ] Add missing API endpoints for change operations
- [ ] Update Roundup schema for missing fields
- [ ] Verify all scenarios pass locally and in CI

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
