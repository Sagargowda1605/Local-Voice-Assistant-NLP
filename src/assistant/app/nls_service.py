import spacy
import dateparser
from datetime import datetime
from typing import Dict, List, Optional

nlp = spacy.load("en_core_web_sm")

def extract_event_info(text: str) -> Dict[str, Optional[str]]:
    doc = nlp(text)
    
    extracted = {
        "title": None,
        "start_time": None,
        "end_time": None,
        "location": None,
        "description": None
    }

    used_indices=set()
    date_entries=[]
    location_entries=[]
    description_entries=[]     

    if "online" in text.lower() or "zoom" in text.lower() or "teams" in text.lower():
        extracted["location"] = "Online"
    
    for ent in doc.ents:
        if ent.label_ in ["DATE","TIME"]:

            for token in ent:
                used_indices.add(token.i)
            date_entries.append(ent.text)
            Full_date=' '.join(date_entries)
            dt_parser=dateparser.parse(Full_date)
            if dt_parser:
                extracted["start_time"] = dt_parser.strftime("%Y-%m-%d %H:%M:%S")
                extracted["end_time"] = dt_parser.replace(hour=dt_parser.hour+1).strftime("%Y-%m-%d %H:%M:%S")
        elif ent.label_ in ["LOC","GPE","ORG","FAC"]:
            if extracted["location"] == "Online":
                continue
            for token in ent:
                used_indices.add(token.i)
            location_entries.append(ent.text)
            Full_location=' '.join(location_entries)
            extracted["location"] = Full_location 
        elif ent.label_ in ["ORG","PERSON"]:
            for token in ent:
                used_indices.add(token.i)
            description_entries.append(ent.text)
    if description_entries:
        extracted["description"] = "With: " + ", ".join(description_entries)
    
    for token in doc.noun_chunks:

        chunk_is_used=[chunk.i in used_indices for chunk in token]

        clean_text=token.text.lower()

        boring_words = [
            "i", "me", "my", "we", "us", "our", "you", "he", "she", "it", "they",
            "event", "calendar", "meeting", "schedule", "create", "plan", 
            "interview", "appointment", "let", "'s", "’s"
        ]

        is_boring=clean_text in boring_words or token.root.pos_=="PRON"

        if not any(chunk_is_used) and not is_boring:
            extracted["title"] = token.text
            break
         

    return extracted  
