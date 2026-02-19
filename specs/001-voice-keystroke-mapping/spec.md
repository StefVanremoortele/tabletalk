# Feature Specification: Voice Keystroke Mapping

**Feature Branch**: `001-voice-keystroke-mapping`  
**Created**: February 19, 2026  
**Status**: Draft  
**Input**: User description: "This is a windows application that listens to voice input, pushes the audio to a vosk model to do speech-to-text, and then sends mapped keystrokes to a window handler (which are online poker tables). It contains voice recognition to pick normal words and a hum detector to pickup uhum noise."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Voice/Hum Triggers Table Actions (Priority: P1)

As a player, I can speak a mapped word or make a hum sound to trigger the intended table action on the selected poker table window, so I can play without using the keyboard.

**Why this priority**: This is the core value of the feature: hands-free action execution.

**Independent Test**: Can be fully tested by speaking a mapped word or making the hum signal and verifying the target table receives the intended action.

**Acceptance Scenarios**:

1. **Given** the app is listening and a target table window is selected, **When** the user speaks a mapped command (e.g., "check"), **Then** the target table receives the mapped keystroke and performs the intended action.
2. **Given** the app is listening and a target table window is selected, **When** the user makes the mapped hum sound, **Then** the target table receives the mapped keystroke and performs the intended action.

---

### User Story 2 - Configure Mappings and Target Table (Priority: P2)

As a player, I can define which words and hum signals map to specific keystrokes and choose the target table window, so the system matches my preferred controls.

**Why this priority**: Accurate and customizable mappings are required for the core workflow to be reliable and usable.

**Independent Test**: Can be tested by creating a mapping, selecting a table window, and confirming the mapping triggers the correct action on that table.

**Acceptance Scenarios**:

1. **Given** the user can manage mappings, **When** they assign a word or hum to a specific keystroke, **Then** that mapping is saved and used for future commands.
2. **Given** multiple poker table windows are open, **When** the user selects a target table, **Then** commands are routed only to that selected table.

---

### User Story 3 - Prevent Unintended Actions (Priority: P3)

As a player, I can pause listening or have unrecognized input ignored, so background noise does not trigger unwanted actions.

**Why this priority**: Preventing accidental actions protects users from costly mistakes.

**Independent Test**: Can be tested by pausing listening and by speaking non-mapped phrases and confirming no action is triggered.

**Acceptance Scenarios**:

1. **Given** listening is paused, **When** the user speaks or hums, **Then** no keystrokes are sent.
2. **Given** listening is active, **When** the user speaks an unmapped phrase or makes a non-matching sound, **Then** no keystrokes are sent.

---

### Edge Cases

- What happens when no poker table windows are detected or the selected table closes?
- How does the system handle multiple tables with similar window titles?
- What happens when the microphone is unavailable or permission is revoked?
- How does the system behave during very loud background noise or overlapping speech?
- What happens if a command is recognized while focus is on a non-table window?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow users to map spoken words to specific keystrokes.
- **FR-002**: The system MUST allow users to map a hum signal to a specific keystroke.
- **FR-003**: The system MUST allow users to select a target poker table window from detected tables.
- **FR-004**: The system MUST send mapped keystrokes only to the selected target window.
- **FR-005**: The system MUST ignore speech or sounds that are not mapped to actions.
- **FR-006**: The system MUST provide a way to pause and resume listening.
- **FR-007**: The system MUST provide clear feedback when a command is recognized and an action is sent.

### Key Entities *(include if feature involves data)*

- **Voice Command**: A spoken word or phrase that can be recognized and mapped to an action.
- **Hum Signal**: A non-verbal sound pattern used to trigger a mapped action.
- **Action Mapping**: The association between a voice command or hum signal and a specific keystroke.
- **Target Window**: The selected poker table window that receives mapped keystrokes.

## Scope

In Scope: Listening for mapped voice commands and a hum signal, routing mapped keystrokes to a selected poker table window, and providing user feedback and control to pause listening.

Out of Scope: Automated gameplay decisions, strategy assistance, or actions for non-poker applications.

### Assumptions

- Users have at least one poker table window open and can select a target table.
- Mappings are user-specific and persist between sessions unless changed by the user.
- Feedback can be visual or audio, as long as it clearly indicates the recognized command and action.

### Dependencies

- Access to microphone input and permission to listen for commands.
- Ability to detect and target poker table windows for sending keystrokes.

### Acceptance Criteria

- **AC-001**: For any mapped voice command, the selected table receives the intended keystroke within 1 second.
- **AC-002**: For any mapped hum signal, the selected table receives the intended keystroke within 1 second.
- **AC-003**: When listening is paused, no keystrokes are sent regardless of input.
- **AC-004**: Unmapped speech or sounds do not trigger keystrokes.
- **AC-005**: Commands are routed only to the selected target table window.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 95% of mapped voice or hum commands trigger the intended table action in a typical quiet environment.
- **SC-002**: The intended table action occurs within 1 second of completing a recognized command.
- **SC-003**: Unintended actions caused by background noise occur less than once per hour of active use.
- **SC-004**: Users can configure a basic set of mappings and select a target table in under 5 minutes on first use.
- **SC-005**: 90% of users report they can complete primary table actions hands-free on their first attempt.
