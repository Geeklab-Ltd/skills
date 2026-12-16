---
name: ios-first-submission
description: Prepare a first iOS App Store submission or a response to a Guideline 2.1 new-app information request. Produce App Review Notes, a physical-device recording shot list, and a build-specific readiness check.
---

# Prepare a first iOS App Store submission

Give the app owner a packet a reviewer can use to launch the submitted build, reach its main features, and see the expected results. Use the six topics in the [Notes template](assets/app-review-notes.txt) as the owner's preparation standard. If Apple sent a message, match its specific requests. Apple can ask for different evidence in different reviews.

## Establish what the reviewer will see

Identify the app, version, build number, supported device platforms, intended users, and distribution method. Inspect available release configuration, screens, feature flags, backend dependencies, storefront settings, and submission materials. Trace one real task from launch to its useful result. Use the labels shown in the candidate build. Check which features depend on a role, purchase, region, account, sample file, or external service.

Use the evidence available before asking the owner. Source code can establish an implemented path. A device test establishes whether that path works in this build. Use a dated owner or tester report if direct testing is unavailable. Attribute it. List unknowns and ask for the smallest item that resolves each one.

## Test and record the candidate

- **Physical-device QA.** For every supported device platform, record the device model, OS version, app version and build, date, path tested, expected result, and observed result. Start with a clean install. Test launch, setup, the main task, and each applicable review path below. TestFlight can deliver the candidate. A simulator run or a TestFlight upload alone does not establish a device pass.
- **Recording.** Write a shot list with the app's actual controls and expected screen after each action. Capture the candidate on a physical device running the latest released OS for the platform. Verify the OS version at capture time. Begin with the app icon and tap it to launch. Follow a typical user's task through its visible result. Use demo data. Keep passwords, notifications, and personal data out of the video.
- **Accounts.** If the app supports registration, show registration, login, and how to initiate account deletion from the app. Show login for existing-account-only apps. Use a disposable account for the deletion demonstration. Keep every reviewer account usable.
- **User-generated content.** If users can share content, show where another user sees it, how to report the content, and how to block its author. Demonstrate the result of each action with test accounts.
- **Paid features.** Show how to reach the paid offer and access the unlocked feature. Verify the path using the appropriate test purchase environment or reviewer entitlement. State which access method the reviewer should use.
- **Playback.** Watch the recording from start to finish. Check that the device and build match the QA record. If the video is linked, test playback from a signed-out session without staff permissions. If attached, identify the exact filename in Notes. Add timestamps for conditional flows when they help the reviewer.

## Draft App Review Information

Fill in the [plain-text Notes template](assets/app-review-notes.txt) for the selected version in App Store Connect. Keep internal tests and open questions in a separate owner checklist. Use short numbered actions. Give the reviewer a visible success condition.

- Provide a working demo account for each required role. Use the App Review Information sign-in fields for the primary account. For additional roles, tell the owner exactly which review-only credentials to enter in the private Notes field. Verify sign-in from a fresh device without staff intervention, including any invitation or verification step. Keep the service, sample data, and accounts available throughout review. Keep credentials out of shared drafts, source control, and recordings.
- For each core external service, name the provider and the feature it enables. Check server-side providers as well as app SDKs. Include authentication, data, payments, and AI when used. Confirm any claim that the app works entirely on-device.
- Check feature availability across the offered regions. Explain differences and how to review them. A storefront list alone does not establish that the features are identical.
- For regulated services or protected third-party material, identify the service or material, the rights holder or issuing authority, the authorized entity, and the relevant territory. Identify the license, permission, or other evidence Apple can inspect. Ask the owner for missing proof. Make a statement of inapplicability only when the facts support it.

## Check the submission materials

| Check | Evidence to inspect |
| --- | --- |
| Completeness and access · 2.1 | The device QA record covers each supported platform. The candidate completes the main flow without a crash or blocker. Each role can reach its features. Sample files open and review links work. |
| Store screenshots · 2.3.3 | Inspect the actual listing images. They show the app performing recognizable tasks. A set showing only title art, login, or a splash screen needs revision. |
| In-App Purchase · 3.1.1 | For applicable products, check identifiers against the build, required metadata, review screenshots, availability, and the purchase path. Verify that first In-App Purchases or subscriptions are included with the app version for review. A local StoreKit configuration alone cannot verify this. |
| Intended audience and distribution · 3.2 | Compare the people who can obtain access with the chosen distribution method. If access is limited to named businesses, organizations, or employees, assess private custom distribution or unlisted distribution as appropriate. Explain the fit. An unlisted link can be shared. |

## Deliver the packet

1. Give the owner a readiness result for this build and this packet. Use **Ready** only when evidence covers every applicable check. Use **Missing evidence** for unverified items and **Blocked** for known failures. Give the exact next action for each open item. Record the reason when a check does not apply.
2. Provide the Notes as a separate plain-text block. If facts, links, or private credential entries are pending, label the Notes as a draft. Use a specific fill-in marker for each missing item. Remove drafting prompts before calling the Notes ready to paste.
3. Include the tailored shot list and device QA record. Distinguish planned shots and tests from completed ones. If the build changes, recheck affected flows and replace stale evidence. Prepare drafts by default. Editing App Store Connect, uploading material, and submitting for review each need authorization for that action.

Consult current Apple guidance when a policy or App Store Connect step affects the result. [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) · [App Review Information fields](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/) · [TestFlight](https://developer.apple.com/testflight/) · [In-App Purchase setup](https://developer.apple.com/help/app-store-connect/configure-in-app-purchase-settings/overview-for-configuring-in-app-purchases/) · [Distribution methods](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/set-distribution-methods/)
