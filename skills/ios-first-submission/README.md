# Prepare your first iOS App Store submission

[![Repository installs on skills.sh](https://skills.sh/b/Geeklab-Ltd/skills)](https://skills.sh/Geeklab-Ltd/skills)

Use `ios-first-submission` to prepare a first submission or answer a request for more information under App Review Guideline 2.1. The skill helps you show a reviewer how to reach a key feature and check the result in the submitted build.

## Installation

You need Node.js, npm, internet access, and an AI app supported by the [skills installer](https://skills.sh/docs/cli).

```sh
npx skills add Geeklab-Ltd/skills --skill ios-first-submission
```

Follow the installer prompts to select a supported AI app and an installation location. See the [installer documentation](https://github.com/vercel-labs/skills) for supported apps and options. You can install the skill without a Geeklab account, MCP connection, or private catalog token.

## Requirements

The skill includes written instructions and a plain-text template. It needs no API key. To check a build, provide test results from a physical device or test the build yourself. You need access to App Store Connect to verify submission settings and enter the final notes.

## What to provide

- The app version, build number, supported devices, and intended audience.
- The steps a user takes to complete one main task. Include any sign-in, purchase, or regional restrictions.
- Available evidence from the candidate build, such as screenshots, physical-device test results, and a recording.
- Apple's exact request, if you received one. Remove personal data and credentials before sharing it.

You can start with partial information. Include the test date and build number so the reviewer can match the results to the right version.

## Example requests

> Prepare our first App Store submission for version 1.0, build 42. A user signs in, imports a sample file, and exports a report. Use the attached test results. Draft the review notes and list any steps we still need to record.

> Apple asked how reviewers can access the paid features under Guideline 2.1. Compare the attached request with our review notes. Draft a response and flag anything we still need to verify.

## What you get

- Plain-text App Review Notes based on the [included template](assets/app-review-notes.txt).
- A shot list for a physical-device recording and a record of planned and completed tests.
- A readiness result for the build and its review materials. Each open item includes a next action.

## Troubleshooting

**Missing evidence** means a check still needs verification. If you have only simulator results, run the same steps on a physical device. Record the device model, OS version, build, date, and observed result.

**Blocked** means a check failed. For example, if the recording requires staff access, fix the permissions and test playback while signed out.

## Limits

The skill prepares drafts. It does not provide a device, record the app, or grant access to App Store Connect. Keep passwords out of shared drafts and recordings. Enter review credentials privately in App Store Connect.

A **Ready** result applies only to the build and evidence checked. Apple decides whether to approve the app. Follow Apple's specific request and consult the current [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/).
