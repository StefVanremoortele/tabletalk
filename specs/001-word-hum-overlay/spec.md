# Feature Specification: Real-Time Speech Overlay Bubble

**Feature Branch**: `[001-word-hum-overlay]`  
**Created**: 2026-02-19  
**Status**: Draft  
**Input**: User description: "I would like to have an overlay in windows, a text bubble, that contains the captured word, or writes hum in case of hum detection. Put it on the top center of the screen. It should show the last word or hum for .5 second and then fade away. When a new word is detected while the bubble is showing, the text should be replaced"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Instant Audio Feedback (Priority: P1)

As a user running voice capture, I want a small on-screen bubble to immediately show the latest recognized word or "hum" so I can confirm what the system heard without checking logs or a separate window.

**Why this priority**: Immediate feedback is the core value of the feature and the main reason the overlay exists.

**Independent Test**: Can be fully tested by generating one recognized word and one hum event, then verifying that each appears in the overlay at the top center of the screen.

**Acceptance Scenarios**:

1. **Given** voice capture is active and a word is recognized, **When** recognition completes, **Then** the overlay shows that word in a text bubble at the top center of the screen.
2. **Given** hum detection is active and a hum is detected, **When** detection completes, **Then** the overlay shows "hum" in the same top-center text bubble.

---

### User Story 2 - Replace Active Bubble Content (Priority: P2)

As a user, I want newly detected audio events to replace the currently displayed text so the overlay always reflects the most recent input.

**Why this priority**: Correctness of the latest displayed event prevents stale feedback and reduces user confusion.

**Independent Test**: Can be tested by triggering two different events within the bubble visibility period and verifying only the latest text remains displayed.

**Acceptance Scenarios**:

1. **Given** a bubble is currently showing prior text, **When** a new word is detected before the bubble disappears, **Then** the bubble text is replaced with the new word immediately.
2. **Given** a bubble is currently showing prior text, **When** a hum is detected before the bubble disappears, **Then** the bubble text is replaced with "hum" immediately.

---

### User Story 3 - Short-Lived Non-Intrusive Display (Priority: P3)

As a user, I want the bubble to disappear shortly after each event so it provides feedback without permanently obstructing the screen.

**Why this priority**: Transient display behavior improves usability and prevents persistent visual clutter.

**Independent Test**: Can be tested by triggering a single event, timing visibility, and confirming that the bubble fades away after the defined display window.

**Acceptance Scenarios**:

1. **Given** an event has been shown, **When** 0.5 seconds elapse with no newer event, **Then** the bubble begins fading and disappears.
2. **Given** no event is detected, **When** the system remains idle, **Then** no bubble is shown.

---

### Edge Cases

- Multiple events arrive in very rapid succession (faster than the display timeout): the bubble should continue showing only the newest event.
- The same word or repeated hum is detected consecutively: each event should still refresh the bubble visibility period.
- An event occurs while the prior bubble is mid-fade: the bubble should return to a fully readable state with updated text.
- No detection events occur for an extended period: no stale text remains visible.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST display a text bubble overlay at the top center of the primary screen area.
- **FR-002**: The system MUST show the most recently captured recognized word in the bubble when a word detection event occurs.
- **FR-003**: The system MUST show the text "hum" in the bubble when a hum detection event occurs.
- **FR-004**: The system MUST display only one bubble at a time.
- **FR-005**: The system MUST keep each displayed event visible for 0.5 seconds from the time of that event before fade-out begins.
- **FR-006**: The system MUST fade the bubble out after the 0.5-second visibility window and fully hide it when fade-out completes.
- **FR-007**: If a new event arrives while the bubble is visible or fading, the system MUST immediately replace the existing text with the new event text.
- **FR-008**: When text is replaced by a new event, the system MUST restart the visibility timing from that new event.
- **FR-009**: The system MUST not display any bubble content when there is no recent word or hum event.

### Key Entities *(include if feature involves data)*

- **Detection Event**: A single recognized input item containing event type (word or hum), display text, and event timestamp.
- **Overlay Display State**: The current on-screen bubble state containing current text, visibility start time, and fade status.

## Assumptions

- The feature is intended for a single active display context at a time.
- Top-center placement refers to a visually centered position near the upper edge of the screen with enough margin to avoid clipping.
- "Fade away" is interpreted as a visible transition to fully hidden state after the 0.5-second hold period.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In at least 95% of detection events, users see the corresponding text bubble appear within 200 milliseconds of the event.
- **SC-002**: In at least 95% of single-event cases, the bubble starts fading after 0.5 seconds (+/- 0.1 seconds) and reaches fully hidden state without manual action.
- **SC-003**: In 100% of tested overlapping-event scenarios, the bubble shows only the most recent event text and never displays two messages simultaneously.
- **SC-004**: In usability checks, at least 90% of users report that the overlay feedback is noticeable but not persistently obstructive during normal use.
