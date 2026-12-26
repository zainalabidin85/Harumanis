# Ai-Harumanis on Google Play: Data safety and app content answers

Based on the 1.12.0 (22) code, the live API and Google's form definitions, checked on 26 December 2026. Review it again whenever the app collects something new.

## Overview questions

| Question | Answer |
|---|---|
| Does your app collect or share any of the required user data types? | Yes |
| Is all of the user data collected by your app encrypted in transit? | Yes |
| Account creation method | Username and password (the username is an email address) |
| Delete account URL | https://mlharum.unitani.com/delete-account |
| Can users ask for some data to be deleted without deleting the account? | No. This question is optional. |
| Do you provide a way for users to request that their data is deleted? | Yes |
| Independent security review | No |

## Data types to tick

For every row, answer "Is this data processed ephemerally?" with No.

| Data type | Collected | Shared | Required or optional | Purposes when collected | What it is |
|---|---|---|---|---|---|
| Name | Yes | Yes | Required | App functionality, Account management | Account name. DOA Perlis accounts can see it. |
| Email address | Yes | No | Required | Account management | Login and password reset |
| User IDs | Yes | No | Required | App functionality, Account management | Account number on our server |
| Phone number | Yes | Yes | Optional | App functionality, Account management | Phone and WhatsApp. DOA Perlis accounts can see the phone number. |
| Other info (Personal info) | Yes | No | Required | App functionality | Knuckle measurement, asked for before the first scan |
| User payment info | Yes | No | Optional | App functionality | Bank name, account number and holder name for payouts |
| Approximate location | Yes | No | Optional | App functionality | Tree position when the user allows only approximate location |
| Precise location | Yes | No | Optional | App functionality | GPS position of each tree |
| Photos | Yes | No | Required | App functionality | Scan photos (not stored) and farm photos (stored) |
| Other user-generated content | Yes | Yes | Required | App functionality | Farm name and location, tree notes, fruit records. DOA Perlis accounts see the farm name, location and counts. |
| App interactions | Yes | Yes | Required | Analytics | Map panning and zooming, sent by the Google Maps SDK |
| Crash logs | Yes | Yes | Required | Analytics | Crashes inside the Google Maps SDK |
| Diagnostics | Yes | Yes | Required | Analytics | Device model, OS and SDK version, sent by the Google Maps SDK |
| Device or other IDs | Yes | Yes | Required | App functionality, Developer communications, Analytics | Notification token, Firebase installation ID, Google Maps SDK identifier |

For the rows marked Shared, the form also asks why the data is shared:

- Name, Phone number, Other user-generated content: App functionality.
- App interactions, Crash logs, Diagnostics, Device or other IDs: Analytics.

Leave everything else unticked, including Address, Purchase history, Contacts, Messages, Audio, Videos, Files and docs, Calendar, Health and fitness, and Web browsing. Buyer addresses and orders belong to Beli Harumanis, which needs its own form.

## Why these answers

**Sharing with DOA Perlis.** Google counts a transfer to any organisation other than you or your service providers as sharing. The department uses the data for its own yield reports, so it is not your service provider.

**Location not shared.** Since 26 December 2026 the API returns tree and farm GPS positions only to the farm owner. Beli Harumanis users and DOA accounts do not receive them. The map tiles come from Google Maps, but the tree positions are drawn on the phone.

**Photos not shared.** Scan photos go only to our server. The app presents farm photos as something you add to attract buyers, so users expect them to be seen.

**Google Maps SDK.** Google says the SDK sends device details, crash data, IP address, an identifier and possibly map gestures, used to improve Google's own services. Google's page does not say whether to declare this as shared. Yes is the cautious choice.

**Payments.** The bank details are read only by the user and the Ai-Harumanis admin.

Sources: [Google Play Data safety](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en), [Maps SDK disclosure](https://developers.google.com/maps/documentation/android-sdk/play-data-disclosure), [Firebase disclosure](https://firebase.google.com/docs/android/play-data-disclosure).

## Other App content forms

| Form | Answer |
|---|---|
| Ads | No, the app has no ads |
| Advertising ID | No. The release build does not have the AD_ID permission. |
| App access | All or some functionality is restricted: login required. Use the text below. |
| Target audience | 18 and over |
| Government app | No |
| Financial features | None. Selling is paused; answer again if it reopens. |
| Health | None |
| News app | No |

For the content rating questionnaire, choose the category for utility, productivity and other apps. Answer No to violence, sexual content, bad language, drugs and gambling. Answer No if asked whether the app shares the user's location with other users. Answer Yes if asked whether users' content can be seen by others, because listed farms show photos.

### App access instructions

Create a demo farmer account first, with a farm, a few trees and some fruit, then enter its email and password in the form with this note:

```access
Sign in with the email and password provided. The account already has a farm with trees and fruit. To test a scan, open My Trees, choose a tree and tap + Add Fruit. A scan needs a real mango with a hand or printed reference sticker beside it, so other photos will correctly return "No mangoes detected". The app language can be changed with the BM | EN switch on the login screen.
```
