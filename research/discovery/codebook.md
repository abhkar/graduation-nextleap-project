# Codebook

Used identically by Claude, the keyword baseline and the human golden-set labeller.

| Theme id | Meaning | Solvable from customer side? |
|---|---|---|
| `SERVICE_QUALITY` | The job itself was poor, incomplete, damaged something, or did not fix the problem (e.g. AC stopped cooling again, cleaning missed areas, bad haircut). | yes |
| `PRO_RELIABILITY` | Professional was late, did not show up, cancelled, was rude, upsold aggressively, or asked to deal outside the app. | no (pricing / pro management are out of scope) |
| `PRICE_VALUE` | Customer finds it too expensive, feels overcharged, surprised by extra charges, or compares price unfavourably with local options. | no (pricing / pro management are out of scope) |
| `BOOKING_FRICTION` | Hard to book: no slots, app bugs, payment failures, forced reschedules, confusing flow, OTP/login problems. | yes |
| `SUPPORT_RESOLUTION` | Problem with customer care, refunds, warranty claims, complaint not resolved, bot-only support. | yes |
| `TRUST_SAFETY` | Concerns about letting a stranger in, theft, harassment, hygiene or safety of the household. | yes |
| `LOW_NEED_FREQUENCY` | The service is a one-off or rare need (deep cleaning, appliance install, pest control), so there is no reason to book again soon. | yes |
| `NO_TRIGGER_FORGOT` | Customer simply didn't think of UC when the need came back, forgot the app, uninstalled it, or had no reminder at the right time. | yes |
| `LOCAL_ALTERNATIVE` | Went back to a local salon, building helper, known electrician, or hired the UC professional directly / via another app. | yes |
| `CATEGORY_UNAWARE` | Customer only knows UC for one category and does not realise it offers others they need (e.g. used only for salon, unaware of AC/plumbing). | yes |
| `POSITIVE_HABIT` | Signals of why people DO come back: consistent quality, favourite professional, subscription/plan, convenience, habit of booking monthly. | yes |
| `OTHER` | Generic praise or complaint with no usable reason, off-topic, spam, or about UC as an employer / investment. | yes |

```
PRIMARY THEME (pick exactly one; the main reason expressed):
- SERVICE_QUALITY: The job itself was poor, incomplete, damaged something, or did not fix the problem (e.g. AC stopped cooling again, cleaning missed areas, bad haircut).
- PRO_RELIABILITY: Professional was late, did not show up, cancelled, was rude, upsold aggressively, or asked to deal outside the app.
- PRICE_VALUE: Customer finds it too expensive, feels overcharged, surprised by extra charges, or compares price unfavourably with local options.
- BOOKING_FRICTION: Hard to book: no slots, app bugs, payment failures, forced reschedules, confusing flow, OTP/login problems.
- SUPPORT_RESOLUTION: Problem with customer care, refunds, warranty claims, complaint not resolved, bot-only support.
- TRUST_SAFETY: Concerns about letting a stranger in, theft, harassment, hygiene or safety of the household.
- LOW_NEED_FREQUENCY: The service is a one-off or rare need (deep cleaning, appliance install, pest control), so there is no reason to book again soon.
- NO_TRIGGER_FORGOT: Customer simply didn't think of UC when the need came back, forgot the app, uninstalled it, or had no reminder at the right time.
- LOCAL_ALTERNATIVE: Went back to a local salon, building helper, known electrician, or hired the UC professional directly / via another app.
- CATEGORY_UNAWARE: Customer only knows UC for one category and does not realise it offers others they need (e.g. used only for salon, unaware of AC/plumbing).
- POSITIVE_HABIT: Signals of why people DO come back: consistent quality, favourite professional, subscription/plan, convenience, habit of booking monthly.
- OTHER: Generic praise or complaint with no usable reason, off-topic, spam, or about UC as an employer / investment.

REBOOK SIGNAL (pick one):
- WONT_RETURN: Explicitly says they will not book again / uninstalled / switched away.
- WILL_RETURN: Explicitly says they will book again or recommends repeat use.
- REPEAT_USER: Describes themselves as an existing repeat customer.
- UNCLEAR: No signal about future bookings.

SERVICE CATEGORY: one of salon_women, salon_men, spa_massage, cleaning, pest_control, ac_appliance_repair, electrician_plumber_carpenter, painting, water_purifier, smart_locks_products, other, unknown
```
