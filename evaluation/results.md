# Evaluation · Multilingual Citizen Complaint & Helpline Triage

- **Model used:** `param2-embedding` (`2048` dimensions) — zero other AI models.
- **Languages tested (14):** English, Hindi, Hinglish, Punjabi, Marathi, Tamil, Telugu, Bengali, Gujarati, Kannada, Malayalam, Odia, Assamese, Urdu.
- **Batch routing accuracy (5 languages):** **8 / 8 (100%)**
- **Extra-language stress test (9 languages):** **8 / 9 (89%)**
- **Overall routing accuracy:** **16 / 17 (94%)**
- **Duplicate detection threshold:** `0.75` (batch), `0.72` (live widget).

## 1. Batch Routing & Urgency (5 Languages)

| # | Language | Incoming Complaint | Routed Department | Score | Urgency |
|---|---|---|---|---|---|
| 1 | Hindi | हमारे इलाके में दो दिन से पानी नहीं आ रहा है | Water Supply | 0.69 | MEDIUM |
| 2 | English | No water supply in Sector 14 since yesterday morning | Water Supply | 0.69 | MEDIUM |
| 3 | Hinglish | Main road pe bahut bada gadda hai, accident ho sakta hai | Roads & Traffic | 0.79 | HIGH |
| 4 | English | Street light is not working near the bus stand | Electricity | 0.71 | MEDIUM |
| 5 | Punjabi | ਸੜਕ 'ਤੇ ਬਹੁਤ ਟੋਏ ਹਨ, ਗੱਡੀ ਚਲਾਉਣੀ ਔਖੀ ਹੈ | Roads & Traffic | 0.83 | MEDIUM |
| 6 | Marathi | कचरा गाडी आज आली नाही, खूप दुर्गंधी येत आहे | Sanitation | 0.76 | MEDIUM |
| 7 | Hinglish | Bijli subah se gayi hui hai, invertor bhi band ho gaya | Electricity | 0.72 | MEDIUM |
| 8 | English | Garbage has not been picked up for 4 days near the park | Sanitation | 0.73 | MEDIUM |

## 2. Cross-Lingual Duplicate Detection
- **Hinglish pothole ↔ Punjabi pothole:** `0.88` similarity (correctly merged).
- **Marathi garbage ↔ English garbage:** `0.75` similarity (correctly merged).
- **Summary:** `8 raw complaints → merged into 7 unique tickets` at threshold `0.75`.

## 3. Live Interactive Query Test
- **Query (Hinglish):** `"paani ki pipeline toot gayi hai"`
- **Routed Department:** `Water Supply` (`0.791`)
- **Priority:** `MEDIUM` (`0.727`)
- **Duplicate Match:** `"हमारे इलाके में दो दिन से पानी नहीं आ रहा है"` (`0.733`)

## 4. 9-Language Stress Test

| Result | Language | Incoming Complaint | Predicted Dept | Score | Urgency |
|---|---|---|---|---|---|
| ✅ | Tamil | எங்கள் பகுதியில் இரண்டு நாட்களாக தண்ணீர் வரவில்லை | Water Supply | 0.66 | MEDIUM |
| ❌ | Telugu | మా వీధిలో వీధిలైట్ పని చేయడం లేదు | Roads & Traffic *(expected Electricity)* | 0.69 | MEDIUM |
| ✅ | Bengali | রাস্তায় খুব বড় গর্ত আছে, দুর্ঘটনা ঘটতে পারে | Roads & Traffic | 0.81 | HIGH |
| ✅ | Gujarati | અમારા વિસ્તારમાં ચાર દિવસથી કચરો ઉપાડવામાં આવ્યો નથી | Sanitation | 0.70 | MEDIUM |
| ✅ | Kannada | ನನ್ನ UPI ಪೇಮೆಂಟ್ ವಿಫಲವಾಗಿದೆ, ಹಣ ಕಟ್ ಆಗಿದೆ | Digital / UPI | 0.81 | MEDIUM |
| ✅ | Malayalam | ഇന്നലെ മുതൽ ഞങ്ങളുടെ പ്രദേശത്ത് വൈദ്യുതി ഇല്ല | Electricity | 0.73 | MEDIUM |
| ✅ | Odia | ରାସ୍ତାରେ ବହୁତ ବଡ଼ ଗାତ ଅଛି, ଗାଡ଼ି ଚଲାଇବା କଷ୍ଟକର | Roads & Traffic | 0.79 | MEDIUM |
| ✅ | Assamese | আমাৰ অঞ্চলত দুদিন ধৰি পানী অহা নাই | Water Supply | 0.64 | MEDIUM |
| ✅ | Urdu | ہمارے علاقے میں کچرا نہیں اٹھایا گیا، بہت بدبو ہے | Sanitation | 0.77 | MEDIUM |
