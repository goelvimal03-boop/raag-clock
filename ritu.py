"""Which ritu (season) a raag belongs to. Raags with no sourced season get "" and count as all-season.

Sources
- Hindol/Vasant, Deepak/Grishma, Megh/Varsha, Bhairav/Sharad, Shree/Hemant, Malkauns/Shishir: the most widely
  followed set, https://vmis.in/ArceCategories/music_in_context_innercat/12 (it notes that old treatises differ)
- Basant in Vasant: https://books.openbookpublishers.com/10.11647/obp.0313/ch2.xhtml
- Bahar in Vasant: https://en.wikipedia.org/wiki/Bahar_(raga)
- Malhar family in Varsha: https://swarajyamag.com/culture/monsoon-musings-swirl-to-the-rhythm-of-the-raindrops-2
- Sarang family and Marwa in Grishma: https://www.drishtiias.com/daily-updates/daily-news-analysis/summer-ragas
"""

RAAGS = {"Hindol": "Vasant", "Deepak": "Grishma", "Marwa": "Grishma", "Megh": "Varsha",
         "Bhairav": "Sharad", "Shree": "Hemant", "Malkauns": "Shishir"}
FAMILIES = {"Basant": "Vasant", "Bahar": "Vasant", "Sarang": "Grishma", "Malhar": "Varsha"}


def ritu(raag):
    if raag in RAAGS:
        return RAAGS[raag]
    return next((r for word, r in FAMILIES.items() if word in raag.split()), "")
