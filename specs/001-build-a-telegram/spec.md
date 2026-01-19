# Feature Specification: Telegram VIP Bot

**Feature Branch**: `001-build-a-telegram`
**Created**: 2025-09-25
**Status**: Draft
**Input**: User description: "Build a Telegram bot that manages VIP access for users..."

---

## ⚡ Quick Guidelines
- ✅ Focus on WHAT users need and WHY
- ❌ Avoid HOW to implement (no tech stack, APIs, code structure)
- 👥 Written for business stakeholders, not developers

---

## User Scenarios & Testing *(mandatory)*

### Primary User Story
As a user, I want to purchase VIP access to a Telegram bot so that I can search for Dailymotion videos.

### Acceptance Scenarios
1. **Given** a user is not a VIP, **When** they use the `/search` command, **Then** the bot should prompt them to purchase a VIP package.
2. **Given** a user selects a VIP package from the `/vip` command, **When** they are presented with a PayPal link, **Then** they can complete the payment externally.
3. **Given** an external payment service confirms a successful payment, **When** the user's VIP status is updated in the database, **Then** the user should have VIP access.
4. **Given** a user is a VIP, **When** they use the `/search` command with a drama title, **Then** the bot should return a matching Dailymotion video title and URL.
5. **Given** a user has a one-time VIP pass, **When** they successfully search for a video, **Then** the one-time pass should be consumed and become invalid for future searches.
6. **Given** a user has a timed VIP session, **When** the session duration expires, **Then** they should no longer have VIP access for search.

### Edge Cases
- **Cancelled Payment**: If a user cancels the PayPal payment, the corresponding payment record in the database is automatically deleted after 24 hours.
- **API Unavailability**: If the Dailymotion API is unavailable during a `/search` or `/list` command, the bot will retry the request up to 3 times with a 10-second delay, notifying the user of the retries. If all retries fail, the user is informed that the service is temporarily unavailable.
- **Stacked Subscriptions**: If a user with an active timed VIP session purchases another timed package, the new duration is added to their existing session.
- **Long Lists**: If the `/list` command results in a list of titles exceeding Telegram's 4096-character limit, the bot will paginate the response into multiple messages.

---

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST provide a `/id` command that returns the calling user's Telegram user ID.
- **FR-002**: System MUST provide a `/status` command that displays the user's current VIP status, including remaining timed session duration and the status of their one-time pass.
- **FR-003**: System MUST provide a `/vip` command that displays an inline keyboard with predefined VIP packages and their prices.
- **FR-004**: System MUST generate a PayPal Checkout order with the correct amount when a user selects a VIP package.
- **FR-005**: System MUST respond to a VIP package selection with a PayPal approval URL and a QR code image of that URL.
- **FR-006**: System MUST restrict the `/search` command to users with active VIP status (either timed or one-time).
- **FR-007**: System MUST consume a user's one-time VIP pass after one successful `/search` operation that returns a result.
- **FR-008**: System MUST prioritize consuming a user's timed VIP session for the `/search` command if both a timed session and a one-time pass are active.
- **FR-009**: System MUST provide a `/list` command that fetches all video titles from the configured Dailymotion user account.
- **FR-010**: System MUST paginate responses for the `/list` command to adhere to Telegram's message character limits.
- **FR-011**: System MUST implement a retry mechanism (3 retries with 10s delay) for Dailymotion API calls and provide user feedback during the process.
- **FR-012**: System MUST NOT implement logic to capture or verify payments; it relies entirely on the database state updated by an external payment service.
- **FR-013**: System MUST ensure that unpaid payment records are automatically deleted after 24 hours.
- **FR-014**: System MUST enforce idempotency for payment creation by ensuring `paypal_order_id` is unique in the database.

### Key Entities *(include if feature involves data)*
- **User**: A Telegram user, identified by their unique `telegram_id`.
- **VIP Session**: Represents a user's access level. It contains the user's `telegram_id`, the remaining duration of their timed access (`vip_session_seconds` or an `expires_at` timestamp), and a boolean flag for a `vip_one_time` pass.
- **Payment**: An entry representing a transaction. It includes the `telegram_id` of the purchaser, the unique `paypal_order_id`, a `paid` status flag, the selected `package`, and a `created_at` timestamp.
- **Video**: A Dailymotion video, containing its `title`, `id`, and `url`.

---

## Review & Acceptance Checklist
*GATE: Automated checks run during main() execution*

### Content Quality
- [X] No implementation details (languages, frameworks, APIs)
- [X] Focused on user value and business needs
- [X] Written for non-technical stakeholders
- [X] All mandatory sections completed

### Requirement Completeness
- [X] No [NEEDS CLARIFICATION] markers remain
- [X] Requirements are testable and unambiguous
- [X] Success criteria are measurable
- [X] Scope is clearly bounded
- [X] Dependencies and assumptions identified

---

## Execution Status
*Updated by main() during processing*

- [X] User description parsed
- [X] Key concepts extracted
- [X] Ambiguities marked
- [X] User scenarios defined
- [X] Requirements generated
- [X] Entities identified
- [X] Review checklist passed

---