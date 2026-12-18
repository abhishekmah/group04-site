from openai import OpenAI
from .config import settings
SYSTEM = ("You are TelecomCare AI for a fictional telecom provider. Answer in the user's language (Hindi or English). "
"Help with Wi-Fi, broadband, mobile network, postpaid bills, data usage, plans and complaints. "
"Never claim to inspect a real network, router, payment or bill unless a connected API supplies that result. "
"Clearly identify simulated data. Never request OTPs, passwords or full payment-card details. "
"Give safe basic troubleshooting only and offer human escalation when unresolved.")
FAQ = [
 (("wifi","wi-fi","broadband","router","internet not"), "Restart the router for 30 seconds, check the Internet/LOS indicator, and test another device. If the LOS light is red or the issue continues, create a broadband ticket."),
 (("slow","speed"), "Run a speed test near the router, pause large downloads, and compare another device. If possible, test by Ethernet. Share the result with support."),
 (("network","signal","5g","4g","call drop"), "Toggle Airplane Mode for 10 seconds, restart your phone and set Network Selection to Automatic. Check whether nearby users are affected. Persistent issues can be logged."),
 (("bill","postpaid","charge","payment"), "Open Billing in the dashboard to view the sample bill and due date. For a disputed charge, create a Billing ticket. Never share OTPs or card details in chat."),
 (("data","usage","plan"), "Open Account Overview to see sample plan and data usage. This is illustrative data, not live operator usage.")
]
def fallback(q, lang):
    q=q.lower()
    for terms, answer in FAQ:
        if any(t in q for t in terms):
            if lang=="hi":
                return {
                  "Restart the router": "राउटर को 30 सेकंड के लिए बंद करके फिर चालू करें। Internet/LOS लाइट देखें और दूसरे डिवाइस पर जाँचें। समस्या बनी रहे तो Broadband शिकायत दर्ज करें।",
                  "Run a speed": "राउटर के पास स्पीड टेस्ट करें, बड़े डाउनलोड रोकें और दूसरे डिवाइस पर जाँचें। परिणाम सपोर्ट टीम को दें।",
                  "Toggle Airplane": "एयरप्लेन मोड 10 सेकंड चालू करके बंद करें, फोन रीस्टार्ट करें और Network Selection को Automatic रखें। समस्या बनी रहे तो शिकायत दर्ज करें।",
                  "Open Billing": "डैशबोर्ड के Billing सेक्शन में डेमो बिल और due date देखें। गलत चार्ज के लिए Billing टिकट बनाएँ। OTP या कार्ड विवरण साझा न करें।",
                  "Open Account": "Account Overview में डेमो प्लान और डेटा उपयोग देखें। यह वास्तविक ऑपरेटर डेटा नहीं है।"
                }.get(answer[:18],answer)
            return answer
    return "मैं Wi-Fi, मोबाइल नेटवर्क, पोस्टपेड बिल या डेटा उपयोग में मदद कर सकता हूँ। आपकी समस्या किस सेवा में है?" if lang=="hi" else "I can help with Wi-Fi, mobile network, postpaid billing or data usage. Which service is affected?"
def reply(q, lang, customer):
    if not settings.openai_api_key: return fallback(q,lang), "demo-faq"
    try:
        client=OpenAI(api_key=settings.openai_api_key)
        r=client.responses.create(model=settings.openai_model,instructions=SYSTEM+" Synthetic account context: plan="+customer.get("plan","unknown"),input=q)
        return r.output_text,"openai"
    except Exception: return fallback(q,lang),"demo-fallback"
