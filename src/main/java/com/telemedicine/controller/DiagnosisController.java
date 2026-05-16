package com.telemedicine.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/diagnosis")
public class DiagnosisController {

    @Value("${ai.service.url}")
    private String aiServiceUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    @PostMapping("/check")
    public ResponseEntity<?> checkSymptoms(@RequestBody Map<String, List<String>> body) {
        try {
            // Forward request to Python AI service
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            // Python service expects { "symptoms": [...] }
            HttpEntity<Map<String, List<String>>> request = new HttpEntity<>(body, headers);

            ResponseEntity<Map> response = restTemplate.postForEntity(
                aiServiceUrl + "/predict", request, Map.class
            );

            return ResponseEntity.ok(Map.of(
                "diagnosis", response.getBody().get("diagnosis")
            ));

        } catch (Exception e) {
            // Fallback: simple rule-based diagnosis if Python service is down
            List<String> symptoms = body.get("symptoms");
            String diagnosis = fallbackDiagnosis(symptoms);
            return ResponseEntity.ok(Map.of("diagnosis", diagnosis));
        }
    }

    private String fallbackDiagnosis(List<String> symptoms) {
        if (symptoms == null || symptoms.isEmpty()) {
            return "No symptoms provided. Please add symptoms to get a diagnosis.";
        }
        Map<String, String> rules = Map.of(
            "fever", "Common Cold or Flu",
            "headache", "Migraine or Tension Headache",
            "cough", "Upper Respiratory Infection",
            "chest pain", "Please consult a cardiologist immediately",
            "dizziness", "Low Blood Pressure or Dehydration",
            "fatigue", "Anemia or Vitamin Deficiency",
            "nausea", "Food Poisoning or Gastroenteritis",
            "back pain", "Muscle Strain or Disc Issues",
            "sore throat", "Pharyngitis or Tonsillitis"
        );
        for (String symptom : symptoms) {
            String lower = symptom.toLowerCase();
            for (Map.Entry<String, String> e : rules.entrySet()) {
                if (lower.contains(e.getKey())) {
                    return "Based on '" + symptom + "': Likely " + e.getValue() +
                           ". Please consult a doctor for proper diagnosis.";
                }
            }
        }
        return "Based on symptoms: " + String.join(", ", symptoms) +
               ". Unable to determine condition. Please consult a general physician.";
    }
}
