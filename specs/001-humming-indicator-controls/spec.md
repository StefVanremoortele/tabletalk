# Feature Specification: Playground Hum Trigger Visibility and Threshold Controls

**Feature Branch**: `[001-humming-indicator-controls]`  
**Created**: 2026-02-19  
**Status**: Draft  
**Input**: User description: "In the playground mode of the app there is a gauge meter to detect humming. I would like to see a clearly visible indicator that the humming sound would have been picked up like it would in the main app. Additionally, I want controls to configure thresholds, using all parameters defined in the config file."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See Hum Trigger State Clearly (Priority: P1)

As a user tuning hum detection, I can immediately see when the current humming signal would trigger a hum action in main mode.

**Why this priority**: The feature is primarily about confidence in hum pickup behavior. Without a clear trigger indicator, the playground cannot validate tuning decisions.

**Independent Test**: Run playground with hum detection enabled, produce a hum event that qualifies for detection, and verify the UI shows a distinct trigger indicator for that event.

**Acceptance Scenarios**:

1. **Given** playground monitoring is active and hum detection is enabled, **When** a hum event meets detection conditions, **Then** the UI displays a high-visibility "hum detected" indicator tied to that event.
2. **Given** playground monitoring is active, **When** no qualifying hum event occurs, **Then** the high-visibility indicator remains in non-triggered state.
3. **Given** a hum event is detected, **When** the event includes an action mapping, **Then** the indicator also shows which configured action would have fired.

---

### User Story 2 - Configure All Hum Detector Parameters (Priority: P2)

As a user calibrating humming behavior, I can edit every hum detector configuration parameter from the playground controls instead of using manual file edits.

**Why this priority**: Direct parameter control is required to make hum tuning practical and repeatable in the playground.

**Independent Test**: Open playground controls, edit each hum detector setting, and verify the updated values are applied and persist when saved.

**Acceptance Scenarios**:

1. **Given** the playground settings panel is visible, **When** I open hum detector settings, **Then** I can view and edit every parameter defined under `settings.hum_detector` in the config file.
2. **Given** I change one or more hum detector parameters, **When** I apply settings, **Then** new detections use the updated values in the same session.
3. **Given** I save changed settings, **When** I restart the playground, **Then** the same values are loaded and shown in the controls.

---

### User Story 3 - Prevent Invalid Threshold Combinations (Priority: P3)

As a user updating detection thresholds, I receive immediate feedback for invalid combinations so I do not run misleading tests.

**Why this priority**: Invalid values create false conclusions during tuning and can break expected behavior parity with main mode.

**Independent Test**: Enter invalid threshold combinations and verify the system blocks apply/save with clear correction guidance.

**Acceptance Scenarios**:

1. **Given** threshold inputs are editable, **When** minimum duration is set above maximum duration, **Then** apply/save is blocked and the issue is explained.
2. **Given** threshold inputs are editable, **When** lower RMS threshold is set above upper RMS threshold, **Then** apply/save is blocked and the issue is explained.
3. **Given** invalid values are corrected, **When** I apply/save again, **Then** the update succeeds without restarting the app outside normal playground flow.

### Edge Cases

- Hum detector is disabled but users still open controls: indicator must clearly show detection is inactive rather than "no hum detected."
- Rapid repeated hums happen during cooldown: the UI should distinguish "detected but suppressed by cooldown" from "not detected."
- Config file omits one or more hum detector fields: controls must still present all expected fields with safe defaults and show the effective value.
- A save/apply attempt occurs while input is degraded or paused: value changes should still validate and report whether they were applied immediately or deferred.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Playground mode MUST display a dedicated hum trigger indicator that is visually distinct from the existing hum level gauge.
- **FR-002**: The hum trigger indicator MUST reflect whether a hum event would trigger the configured hum action under the same detection rules used in main mode.
- **FR-003**: The indicator MUST show the most recent hum-trigger result, including whether an action would fire and which action is configured.
- **FR-004**: Playground controls MUST expose every parameter under `settings.hum_detector` for viewing and editing.
- **FR-005**: Users MUST be able to apply updated hum detector parameter values during an active playground session.
- **FR-006**: Users MUST be able to save updated hum detector parameter values to the config file from playground mode.
- **FR-007**: On startup, playground mode MUST load hum detector values from the config file and show them as the current control values.
- **FR-008**: The system MUST validate hum detector parameter constraints before applying or saving updates.
- **FR-009**: The system MUST block apply/save when `min_duration` is greater than `max_duration` and provide an explicit correction message.
- **FR-010**: The system MUST block apply/save when `rms_threshold` is greater than `rms_max` and provide an explicit correction message.
- **FR-011**: If detection is inactive (for example, disabled or unavailable), the indicator MUST show an explicit inactive/degraded state instead of implying a missed trigger.
- **FR-012**: The system MUST preserve existing playground monitoring behavior (audio levels, captured words, status updates) while adding the new indicator and controls.

### Assumptions

- "All parameters defined in the config file" for this request refers to all fields in `settings.hum_detector`.
- The main value goal is parity in trigger outcome visibility, not visual parity with main mode UI presentation.
- Existing config read/write permissions and workflow remain unchanged.

### Key Entities *(include if feature involves data)*

- **Hum Trigger State**: The current and most recent detection outcome shown to the user, including trigger status, configured action, and last update time.
- **Hum Detector Settings**: User-editable values for all `settings.hum_detector` parameters and their current effective state.
- **Validation Result**: Feedback object indicating whether pending settings are valid, blocked reason(s), and affected parameter(s).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In test sessions with known qualifying hum inputs, 100% of qualifying hum events produce a visible triggered state in playground within one refresh cycle.
- **SC-002**: Users can edit, apply, and save 100% of `settings.hum_detector` parameters from playground mode without manual config file edits.
- **SC-003**: 0 invalid threshold combinations (`min_duration > max_duration`, `rms_threshold > rms_max`) are accepted for apply or save.
- **SC-004**: In usability checks, at least 90% of users can correctly tell within 5 seconds whether their last hum would have triggered an action.
