import os
import re
from transformers import pipeline
from nltk.corpus import wordnet

class OfflineTranslatorEngine:
    def __init__(self):
        print("Memuat model penerjemah AI (ID -> EN)...")
        self.translator_id_en = pipeline("translation", model="Helsinki-NLP/opus-mt-id-en")
        
        print("Memuat model AI Writer (Grammar & Parafrasa)...")
        # Kita ganti modelnya menggunakan Flan-T5 agar lebih pintar memahami instruksi gaya bahasa
        self.ai_writer = pipeline("text2text-generation", model="google/flan-t5-base")
        
        self.glossary = {}

    def add_glossary_rule(self, wrong_word, correct_word):
        self.glossary[wrong_word.strip()] = correct_word.strip()

    def apply_glossary(self, text):
        modified_text = text
        for wrong, correct in self.glossary.items():
            pattern = re.compile(re.escape(wrong), re.IGNORECASE)
            modified_text = pattern.sub(correct, modified_text)
        return modified_text

    def translate(self, text):
        if not text.strip(): return ""
        translation_result = self.translator_id_en(text)
        translated_text = translation_result[0]['translation_text']
        translated_text = self.apply_glossary(translated_text)
        return translated_text

    def correct_grammar(self, english_text):
        if not english_text.strip(): return ""
        # Instruksi khusus untuk memperbaiki grammar
        prompt = f"Fix the grammar of this sentence: {english_text}"
        result = self.ai_writer(prompt, max_length=256)
        return result[0]['generated_text']

    def paraphrase(self, english_text, style="Normal"):
        """Fitur baru ala QuillBot untuk mengubah gaya bahasa"""
        if not english_text.strip(): return ""
        
        # Memberikan instruksi berbeda ke AI berdasarkan gaya yang dipilih
        if style == "Profesional":
            prompt = f"Rewrite this sentence in a highly professional, formal, and business tone: {english_text}"
        else:
            prompt = f"Paraphrase this sentence to sound natural, clear, and easy to read: {english_text}"
            
        result = self.ai_writer(prompt, max_length=256)
        return result[0]['generated_text']

    def lookup_dictionary(self, word):
        synonyms = []
        definitions = []
        synsets = wordnet.synsets(word.strip().lower())
        
        for syn in synsets:
            definitions.append(syn.definition())
            for lemma in syn.lemmas():
                if lemma.name() != word and lemma.name() not in synonyms:
                    synonyms.append(lemma.name().replace('_', ' '))
                    
        return {
            "word": word,
            "definitions": definitions[:3],
            "synonyms": synonyms[:5]
        }