from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

disease_map = {
    'fever': {
        'condition': 'Common Cold or Viral Fever',
        'medicines': ['Paracetamol (500mg) every 6 hours', 'Ibuprofen (400mg) if needed'],
        'suggestions': [
            'Drink plenty of water and fluids (at least 8-10 glasses/day)',
            'Take complete bed rest',
            'Use a cold compress on forehead to reduce fever',
            'Eat light and easily digestible food like khichdi or soup',
        ],
        'precautions': [
            'Avoid going out in cold or rain',
            'Do not take antibiotics without doctor prescription',
            'Consult a doctor immediately if fever exceeds 103°F (39.4°C)',
            'Avoid caffeine and alcohol',
        ],
        'severity': 'Moderate'
    },
    'headache': {
        'condition': 'Migraine or Tension Headache',
        'medicines': ['Paracetamol (500mg)', 'Ibuprofen (400mg)', 'Aspirin (300mg) for adults'],
        'suggestions': [
            'Rest in a quiet, dark room',
            'Apply a cold or warm compress to your head or neck',
            'Stay hydrated — dehydration is a common headache trigger',
            'Practice deep breathing or meditation to reduce stress',
            'Maintain a regular sleep schedule',
        ],
        'precautions': [
            'Avoid bright lights and loud noises',
            'Limit screen time (mobile/laptop)',
            'Avoid skipping meals — low blood sugar triggers headaches',
            'See a doctor if headache is sudden and severe ("thunderclap headache")',
            'Track headache triggers like stress, food, or sleep changes',
        ],
        'severity': 'Mild to Moderate'
    },
    'cough': {
        'condition': 'Upper Respiratory Infection or Bronchitis',
        'medicines': ['Dextromethorphan (cough syrup)', 'Cetrizine for dry cough', 'Ambroxol syrup for wet cough'],
        'suggestions': [
            'Drink warm water with honey and ginger',
            'Gargle with warm salt water 2-3 times daily',
            'Inhale steam for 10 minutes to clear airways',
            'Eat warm soups and avoid cold beverages',
        ],
        'precautions': [
            'Avoid smoking and dusty environments',
            'Cover mouth while coughing to prevent spreading infection',
            'Avoid cold drinks and ice cream',
            'See a doctor if cough lasts more than 2 weeks or has blood',
        ],
        'severity': 'Mild'
    },
    'stomach pain': {
        'condition': 'Gastritis or Indigestion',
        'medicines': ['Antacid (like Gelusil or Eno)', 'Omeprazole (20mg) for acidity', 'Domperidone for bloating'],
        'suggestions': [
            'Eat small, frequent meals instead of large ones',
            'Avoid spicy, oily, and fried food',
            'Drink warm water or ginger tea',
            'Take rest and avoid strenuous activity after meals',
        ],
        'precautions': [
            'Avoid skipping meals or overeating',
            'Do not lie down immediately after eating',
            'Avoid alcohol and carbonated drinks',
            'See a doctor if pain is severe or lasts more than 2 days',
        ],
        'severity': 'Moderate'
    },
    'chest pain': {
        'condition': 'Possible Angina or Cardiac Issue',
        'medicines': ['Do NOT self-medicate — seek emergency care immediately'],
        'suggestions': [
            'Sit down and rest immediately',
            'Call emergency services (108) right away',
            'If prescribed, take Aspirin 325mg (if not allergic)',
            'Stay calm and breathe slowly',
        ],
        'precautions': [
            'Do NOT ignore chest pain — it can be a heart attack',
            'Do NOT drive yourself to the hospital',
            'Avoid any physical exertion',
            'Inform someone nearby immediately',
        ],
        'severity': '🚨 CRITICAL — Seek Emergency Care Immediately'
    },
    'dizziness': {
        'condition': 'Low Blood Pressure or Dehydration',
        'medicines': ['ORS (Oral Rehydration Salt) solution', 'Meclizine (25mg) for vertigo', 'Vitamin B12 supplements if deficient'],
        'suggestions': [
            'Sit or lie down immediately to prevent falling',
            'Drink water or ORS solution',
            'Eat something if you have not eaten recently',
            'Move slowly when changing positions (sitting to standing)',
        ],
        'precautions': [
            'Avoid standing up quickly from sitting or lying position',
            'Avoid driving or operating machinery when dizzy',
            'Stay hydrated throughout the day',
            'See a doctor if dizziness is recurring or accompanied by hearing loss',
        ],
        'severity': 'Mild to Moderate'
    },
    'fatigue': {
        'condition': 'Anemia or Vitamin Deficiency',
        'medicines': ['Iron supplements (Ferrous Sulphate)', 'Vitamin B12 supplements', 'Vitamin D3 supplements'],
        'suggestions': [
            'Eat iron-rich foods: spinach, lentils, dates, pomegranate',
            'Get 7-8 hours of quality sleep every night',
            'Do light exercise like walking for 20-30 minutes daily',
            'Stay hydrated and eat balanced meals regularly',
        ],
        'precautions': [
            'Avoid excessive caffeine — it blocks iron absorption',
            'Do not skip meals',
            'Avoid overworking without rest',
            'Get a blood test (CBC) to check for anemia',
        ],
        'severity': 'Mild'
    },
    'nausea': {
        'condition': 'Food Poisoning or Gastroenteritis',
        'medicines': ['Ondansetron (4mg) for nausea relief', 'ORS solution to prevent dehydration', 'Domperidone (10mg)'],
        'suggestions': [
            'Sip small amounts of water or clear fluids frequently',
            'Eat bland foods: toast, rice, banana, boiled potatoes',
            'Rest and avoid strong smells or spicy food',
            'Try ginger tea or ginger candy to reduce nausea',
        ],
        'precautions': [
            'Avoid solid food until nausea subsides',
            'Do not take heavy or oily meals',
            'Avoid alcohol and smoking',
            'See a doctor if vomiting persists more than 24 hours',
        ],
        'severity': 'Mild to Moderate'
    },
    'back pain': {
        'condition': 'Muscle Strain or Disc Issues',
        'medicines': ['Ibuprofen (400mg) for pain relief', 'Diclofenac gel for topical application', 'Muscle relaxants (consult doctor)'],
        'suggestions': [
            'Apply hot or cold compress to the affected area',
            'Do gentle stretching exercises for back muscles',
            'Maintain proper posture while sitting and standing',
            'Use a firm mattress for sleeping',
        ],
        'precautions': [
            'Avoid lifting heavy objects',
            'Do not sit or stand in one position for long hours',
            'Avoid high heels if back pain is chronic',
            'See a doctor if pain radiates to legs or causes numbness',
        ],
        'severity': 'Moderate'
    },
    'sore throat': {
        'condition': 'Pharyngitis or Tonsillitis',
        'medicines': ['Paracetamol (500mg) for pain', 'Strepsils or throat lozenges', 'Chlorhexidine gargle solution'],
        'suggestions': [
            'Gargle with warm salt water 3-4 times a day',
            'Drink warm liquids: tea with honey, warm soups',
            'Rest your voice as much as possible',
            'Use a humidifier to keep air moist',
        ],
        'precautions': [
            'Avoid cold drinks and ice cream completely',
            'Do not share utensils or drinks with others',
            'Avoid talking loudly or shouting',
            'See a doctor if throat pain is severe or you have difficulty swallowing',
        ],
        'severity': 'Mild'
    },
    'rash': {
        'condition': 'Allergic Reaction or Dermatitis',
        'medicines': ['Cetirizine (10mg) antihistamine', 'Calamine lotion for itching', 'Hydrocortisone cream (0.5%)'],
        'suggestions': [
            'Identify and avoid the allergen causing the rash',
            'Apply cold compress to reduce itching',
            'Keep the affected area clean and dry',
            'Wear loose, cotton clothing',
        ],
        'precautions': [
            'Do not scratch the rash — it can cause infection',
            'Avoid harsh soaps and detergents',
            'Do not use perfumed products on affected area',
            'See a doctor if rash spreads rapidly or causes breathing difficulty',
        ],
        'severity': 'Mild to Moderate'
    },
    'shortness of breath': {
        'condition': 'Asthma or Respiratory Issue',
        'medicines': ['Salbutamol inhaler (if prescribed)', 'Do NOT self-medicate — consult doctor immediately'],
        'suggestions': [
            'Sit upright and lean slightly forward',
            'Breathe slowly through pursed lips',
            'Stay in a well-ventilated area',
            'Use prescribed inhaler if available',
        ],
        'precautions': [
            'Avoid smoke, dust, and strong odors',
            'Do NOT exert yourself physically',
            'Call emergency (108) if breathing is very difficult',
            'Avoid cold air and allergens',
        ],
        'severity': '⚠️ High — Consult Doctor Immediately'
    },
    'joint pain': {
        'condition': 'Arthritis or Rheumatic Condition',
        'medicines': ['Ibuprofen (400mg)', 'Diclofenac sodium gel', 'Glucosamine supplements (for long-term)'],
        'suggestions': [
            'Apply warm compress to painful joints',
            'Do gentle low-impact exercises like swimming or walking',
            'Maintain healthy weight to reduce joint stress',
            'Eat anti-inflammatory foods: turmeric, omega-3 rich fish',
        ],
        'precautions': [
            'Avoid high-impact activities like running or jumping',
            'Do not ignore persistent joint swelling',
            'Avoid staying in one position for too long',
            'Get uric acid and RA factor blood tests done',
        ],
        'severity': 'Moderate'
    },
    'eye pain': {
        'condition': 'Conjunctivitis or Eye Strain',
        'medicines': ['Lubricating eye drops (like Systane)', 'Chloramphenicol eye drops for infection', 'Avoid self-medicating steroid drops'],
        'suggestions': [
            'Rest your eyes — follow 20-20-20 rule (every 20 min, look 20 feet away for 20 sec)',
            'Wash eyes gently with clean, cool water',
            'Use lubricating eye drops if eyes feel dry',
            'Reduce screen brightness and use blue light filter',
        ],
        'precautions': [
            'Do not rub your eyes',
            'Avoid sharing eye makeup or towels',
            'Do not wear contact lenses if eyes are infected',
            'See a doctor if vision is blurred or pain is severe',
        ],
        'severity': 'Mild'
    },
    'ear pain': {
        'condition': 'Ear Infection or Otitis',
        'medicines': ['Paracetamol (500mg) for pain', 'Ear drops (consult doctor before use)', 'Amoxicillin (only if prescribed by doctor)'],
        'suggestions': [
            'Apply warm compress over the ear',
            'Keep the ear dry — avoid water entering the ear',
            'Sleep with the painful ear facing up',
            'Chew gum or yawn to relieve ear pressure',
        ],
        'precautions': [
            'Do not insert cotton buds or fingers into the ear',
            'Avoid swimming until infection clears',
            'Do not use ear drops without doctor advice',
            'See a doctor if pain is severe or there is discharge from ear',
        ],
        'severity': 'Mild to Moderate'
    },
}

def format_response(symptom, info):
    lines = []
    lines.append(f"🔍 SYMPTOM ANALYSIS: {symptom.upper()}")
    lines.append(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    lines.append(f"📋 Possible Condition: {info['condition']}")
    lines.append(f"⚠️  Severity: {info['severity']}")
    lines.append("")

    lines.append("💊 Suggested Medicines:")
    for med in info['medicines']:
        lines.append(f"   • {med}")
    lines.append("")

    lines.append("✅ What You Should Do:")
    for s in info['suggestions']:
        lines.append(f"   • {s}")
    lines.append("")

    lines.append("🚫 Precautions:")
    for p in info['precautions']:
        lines.append(f"   • {p}")
    lines.append("")

    lines.append("⚕️  Note: This is an AI-based preliminary assessment only.")
    lines.append("   Please consult a qualified doctor for proper diagnosis and treatment.")

    return "\n".join(lines)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    symptoms = data.get('symptoms', [])

    if not symptoms:
        return jsonify({'diagnosis': 'No symptoms provided. Please enter your symptoms.'}), 400

    # Find first matching symptom
    for symptom in symptoms:
        symptom_lower = symptom.lower()
        for key, info in disease_map.items():
            if key in symptom_lower:
                diagnosis = format_response(symptom, info)
                return jsonify({
                    'diagnosis': diagnosis,
                    'condition': info['condition'],
                    'severity': info['severity'],
                    'medicines': info['medicines'],
                    'suggestions': info['suggestions'],
                    'precautions': info['precautions']
                })

    # No match found
    return jsonify({
        'diagnosis': (
            f"Symptoms reported: {', '.join(symptoms)}.\n\n"
            "Unable to find a specific match in our database.\n\n"
            "✅ General Advice:\n"
            "   • Drink plenty of water and take rest\n"
            "   • Monitor your symptoms for 24-48 hours\n"
            "   • Eat light, nutritious meals\n\n"
            "⚕️  Please consult a general physician for proper diagnosis."
        ),
        'severity': 'Unknown'
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    print("AI Service running on http://localhost:5000")
    app.run(port=5000, debug=True)