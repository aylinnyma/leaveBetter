# UC5: Validate need

**Type:** CRUD – **Update** (changes the status of a need)
**Primary actor:** Moderator
**Related use cases:** [UC1](UC01-submit-aid-need-with-evidence.md) (creates the pending need), [UC7](UC07-browse-needs-on-map.md) (shows verified needs on the map)

## 1. Use-Case Name

Validate need

### 1.1 Brief Description

A Moderator reviews needs with the status "Pending Review" and either approves them (status "Verified", published on the map) or rejects them with a reason (status "Rejected", not published). The Reporter is notified of the decision, and every decision is logged. The Moderator also checks published needs marked "Under review" and can dismiss an unjustified flag.

Behavior as executable scenarios: [UC5 feature file](/features/UC05_validate_need.feature)

## 2. Flow of Events

### 2.1 Wireframe

![UC5 wireframe – review screen](img/uc05-wireframe.webp)

### 2.2 Activity Diagram

![UC5 activity diagram](img/uc05-diagram.png)

### 2.3 Basic Flow

1. The Moderator opens the review queue.
2. The system lists all needs with the status "Pending Review" and all needs marked "Under review".
3. The Moderator selects a need.
4. The system shows the details, the evidence and the location of the need.
5. The Moderator reviews the information and approves the need.
6. The system sets the status to "Verified".
7. The system publishes the need on the map.
8. The system notifies the Reporter that the need was approved.
9. The use case ends.

### 2.4 Alternative Flows

**A1: Moderator rejects the need** (at step 5)
1. The Moderator chooses "Reject" and enters a reason.
2. The system sets the status to "Rejected" and saves the reason.
3. The need is not published.
4. The system notifies the Reporter, including the reason.
5. The use case ends.

**A2: Rejection reason missing** (at A1, step 1)
1. The system asks for a reason and does not continue without one.
2. The flow continues at A1, step 1.

**A3: Need already handled by another Moderator** (at step 5 or A1)
1. The system informs the Moderator that the need has already been processed.
2. The system refreshes the review queue.
3. The flow continues at step 2.

**A4: Moderator reviews a flagged need** (at step 3)
1. The Moderator selects a "Verified" or "In Progress" need marked "Under review".
2. The system shows the details, the evidence, the location and the reason for the flag.
3. The Moderator finds the flag unjustified and chooses "Dismiss flag".
4. The system removes the "Under review" marker. The status does not change.
5. The system notifies the Reporter that the flag was dismissed.
6. The use case ends.

If the flag is justified, the flow continues with UC11: Reject report.

## 3. Special Requirements

- Each decision is logged with Moderator, date/time and, if rejected, the reason. Each approval or rejection is logged with Moderator, date/time and, if rejected, the reason. Dismissing a flag is not logged.

## 4. Preconditions

- The Moderator is logged in and has the Moderator role.
- At least one need has the status "Pending Review" or is marked "Under review".

## 5. Postconditions

- **Approved:** The need has the status "Verified" and is visible on the map. The Reporter is notified.
- **Rejected:** The need has the status "Rejected" and a saved reason. It is not visible on the map. The Reporter is notified.
- **Flag dismissed:** The marker is removed, the status is unchanged and the Reporter is notified.

## 6. Extension Points

- Reject report (UC11): if the Moderator confirms that the flag on a published need is justified.
