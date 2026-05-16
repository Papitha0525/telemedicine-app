package com.telemedicine.controller;

import com.telemedicine.model.Appointment;
import com.telemedicine.model.User;
import com.telemedicine.repository.AppointmentRepository;
import com.telemedicine.repository.UserRepository;
import lombok.Data;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/appointments")
public class AppointmentController {

    @Autowired private AppointmentRepository appointmentRepository;
    @Autowired private UserRepository userRepository;

    // Doctor names map (matches frontend DOCTORS list)
    private static final Map<Long, String> DOCTOR_NAMES = new HashMap<>() {{
        put(1L, "Dr. Priya Sharma");   put(2L, "Dr. Ravi Kumar");
        put(3L, "Dr. Anita Patel");    put(4L, "Dr. Arjun Nair");
        put(5L, "Dr. Sneha Reddy");    put(6L, "Dr. Vikram Singh");
        put(7L, "Dr. Meena Iyer");     put(8L, "Dr. Suresh Menon");
        put(9L, "Dr. Kavya Nair");     put(10L, "Dr. Rahul Gupta");
        put(11L, "Dr. Lakshmi Devi"); put(12L, "Dr. Aditya Verma");
    }};

    @GetMapping("/my")
    public ResponseEntity<?> getMyAppointments(Authentication auth) {
        User user = getUser(auth);
        List<Appointment> appointments = appointmentRepository.findByPatientOrderByAppointmentTimeDesc(user);

        List<Map<String, Object>> result = appointments.stream().map(a -> {
            Map<String, Object> map = new HashMap<>();
            map.put("id", a.getId());
            map.put("doctor", Map.of("name", a.getDoctorName() != null ? a.getDoctorName() : "Unknown"));
            map.put("appointmentTime", a.getAppointmentTime() != null ? a.getAppointmentTime().toString() : "");
            map.put("notes", a.getNotes());
            map.put("status", a.getStatus().name());
            return map;
        }).collect(Collectors.toList());

        return ResponseEntity.ok(result);
    }

    @PostMapping("/book")
    public ResponseEntity<?> bookAppointment(@RequestBody BookRequest req, Authentication auth) {
        User user = getUser(auth);
        String doctorName = DOCTOR_NAMES.getOrDefault(req.getDoctorId(), "Unknown Doctor");

        Appointment appointment = Appointment.builder()
                .patient(user)
                .doctorId(req.getDoctorId())
                .doctorName(doctorName)
                .appointmentTime(req.getAppointmentTime())
                .notes(req.getNotes())
                .status(Appointment.Status.CONFIRMED)
                .build();

        appointmentRepository.save(appointment);
        return ResponseEntity.ok("Appointment booked successfully");
    }

    private User getUser(Authentication auth) {
        return userRepository.findByEmail(auth.getName())
                .orElseThrow(() -> new RuntimeException("User not found"));
    }

    @Data
    public static class BookRequest {
        private Long doctorId;
        private LocalDateTime appointmentTime;
        private String notes;
    }
    @DeleteMapping("/{id}")
public ResponseEntity<?> deleteAppointment(@PathVariable Long id, Authentication auth) {
    User user = getUser(auth);
    Appointment appointment = appointmentRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("Appointment not found"));

    // Only the patient who booked can delete their appointment
    if (!appointment.getPatient().getId().equals(user.getId())) {
        return ResponseEntity.status(403).body("Not authorized to delete this appointment");
    }

    appointmentRepository.delete(appointment);
    return ResponseEntity.ok("Appointment deleted successfully");
}

}
