# Ejaan khas untuk sebutan TTS sahaja; teks skrin/sari kata kekal ejaan asal.
SPOKEN = {"plantar fasciitis": "plantar fasiaitis", "Sport Massage": "sport massage", "WhatsApp": "Wassap"}
def spoken(t):
    for a, b in SPOKEN.items(): t = t.replace(a, b)
    return t
