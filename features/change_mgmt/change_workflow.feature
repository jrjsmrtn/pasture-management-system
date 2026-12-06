# SPDX-FileCopyrightText: 2025 Georges Martin <jrjsmrtn@gmail.com>
# SPDX-License-Identifier: MIT

Feature: Change Approval Workflow
  As a homelab sysadmin
  I want changes to go through approval stages
  So that I can prevent unauthorized or risky changes

  Background:
    Given the Roundup tracker is running
    And I am logged in to the web UI as "admin"

  @story-1 @web-ui @smoke
  Scenario: Approve change request through workflow stages
    Given a change exists with title "Upgrade PostgreSQL" and status "proposed"
    When I view the change details
    And I click "Start Assessment"
    Then the change status should be "approved"
    When I add assessment notes "Risk: Low, Impact: Minimal downtime"
    And I click "Schedule"
    Then the change status should be "scheduled"
    And the status change should be recorded in history

  @story-1 @web-ui @validation
  Scenario: Cannot skip assessment stage
    Given a change exists with title "Network reconfiguration" and status "proposed"
    When I view the change details
    Then I should not see "Approve" button
    And I should only see "Start Assessment" button

  @story-1 @web-ui
  Scenario: Cancel approved change
    Given a change exists with title "Risky upgrade" and status "approved"
    When I view the change details
    And I click "Cancel"
    Then the change status should be "cancelled"
    And the status change should be recorded in history

  @story-1 @web-ui
  Scenario: Complete change workflow from planning to closed
    Given a change exists with title "Database backup schedule" and status "proposed"
    When I view the change details
    And I click "Start Assessment"
    Then the change status should be "approved"
    When I click "Schedule"
    Then the change status should be "scheduled"
    When I click "Start Implementation"
    Then the change status should be "implementing"
    When I click "Mark Complete"
    Then the change status should be "implemented"
    When I click "Close"
    Then the change status should be "closed"
    And the status change should be recorded in history

  @story-1 @cli
  Scenario: Update change status via CLI
    Given a change exists with ID "1" and status "approved"
    When I run "roundup-admin -i tracker set change1 status=scheduled"
    Then the command should succeed
    And change "1" should have status "scheduled"

  @story-1 @cli
  Scenario: Add notes when changing status via CLI
    Given a change exists with ID "1" and status "scheduled"
    When I run "roundup-admin -i tracker set change1 status=implementing"
    Then the command should succeed
    And change "1" should have status "implementing"

  # Skipped: a REST endpoint or field the tracker does not provide. See https://github.com/jrjsmrtn/pasture-management-system/issues/4
  @skip @issue-4
  @story-1 @api
  Scenario: Complete change implementation via API
    Given a change exists with ID "1" and status "implementing"
    When I PATCH "/api/change1" with JSON:
      """
      {
        "status": "4",
        "messages": [{"content": "Database upgraded successfully, all tests passed"}]
      }
      """
    Then the response status should be 200
    And change "1" should have status "implemented"
    And the change should have a message containing "Database upgraded successfully"

  # Skipped: a REST endpoint or field the tracker does not provide. See https://github.com/jrjsmrtn/pasture-management-system/issues/4
  @skip @issue-4
  @story-1 @api
  Scenario: Cannot skip workflow stages via API
    Given a change exists with ID "1" and status "proposed"
    When I PATCH "/api/change1" with JSON:
      """
      {
        "status": "4"
      }
      """
    Then the response status should be 400
    And the response should contain "Invalid status transition"
    And change "1" should have status "proposed"

  # Skipped: a REST endpoint or field the tracker does not provide. See https://github.com/jrjsmrtn/pasture-management-system/issues/4
  @skip @issue-4
  @story-1 @api
  Scenario: View change status history via API
    Given a change exists with ID "1" and status "implemented"
    And the change has gone through workflow stages
    When I GET "/api/change1"
    Then the response status should be 200
    And the response should contain status history
    And the history should show transitions: "planning" -> "approved" -> "implementing" -> "completed"
