"""Quick supplemental Wikidata fetch for narrow domains (languages, mythology, human body, nature, objects)."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from fetch_wikidata import fetch_dataset, simple_class_query

SUPPLEMENTS = {
    "languages_extra": [
        ("natural_lang", simple_class_query("Q33742", country_prop="wdt:P17", continent_prop="wdt:P30", limit=2500)),
        ("modern_lang", simple_class_query("Q1288568", country_prop="wdt:P17", continent_prop="wdt:P30", limit=2500)),
        ("lang_family", simple_class_query("Q25295", country_prop=None, limit=800)),
    ],
    "mythology_extra": [
        ("myth_char", simple_class_query("Q4271324", group_prop="wdt:P1080", country_prop=None, limit=1500)),
        ("legendary_fig", simple_class_query("Q13002315", country_prop=None, limit=1200)),
        ("myth_deity_sub", simple_class_query("Q178885", prop="wdt:P31/wdt:P279?", country_prop=None, limit=1500)),
        ("myth_place", simple_class_query("Q3895768", country_prop=None, limit=600)),
    ],
    "body_nature_extra": [
        ("plant_sub", simple_class_query("Q756", prop="wdt:P171", country_prop=None, limit=1500)),
        ("flower_sub", simple_class_query("Q506", prop="wdt:P279", country_prop=None, limit=800)),
        ("tree_sub", simple_class_query("Q10884", prop="wdt:P279", country_prop=None, limit=800)),
        ("gemstone", simple_class_query("Q83437", country_prop=None, limit=500)),
        ("anatomy_sub", simple_class_query("Q4936952", prop="wdt:P279", country_prop=None, limit=1200)),
        ("med_specialty", simple_class_query("Q930752", country_prop=None, limit=500)),
    ],
}

if __name__ == "__main__":
    for k, qs in SUPPLEMENTS.items():
        fetch_dataset(k, qs, force=False)
