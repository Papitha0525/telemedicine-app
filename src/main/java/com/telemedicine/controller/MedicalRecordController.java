package com.telemedicine.controller;

import com.telemedicine.model.MedicalRecord;
import com.telemedicine.model.User;
import com.telemedicine.repository.MedicalRecordRepository;
import com.telemedicine.repository.UserRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.nio.file.*;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/records")
public class MedicalRecordController {

    @Autowired private MedicalRecordRepository recordRepository;
    @Autowired private UserRepository userRepository;

    @Value("${file.upload-dir}")
    private String uploadDir;

    @GetMapping("/my")
    public ResponseEntity<?> getMyRecords(Authentication auth) {
        User user = getUser(auth);
        List<MedicalRecord> records = recordRepository.findByPatientOrderByUploadedAtDesc(user);

        List<Map<String, Object>> result = records.stream().map(r -> {
            Map<String, Object> map = new HashMap<>();
            map.put("id", r.getId());
            map.put("fileName", r.getFileName());
            map.put("fileType", r.getFileType());
            map.put("uploadedAt", r.getUploadedAt() != null ? r.getUploadedAt().toString() : "");
            map.put("diagnosis", r.getDiagnosis() != null ? r.getDiagnosis() : "Pending review");
            return map;
        }).collect(Collectors.toList());

        return ResponseEntity.ok(result);
    }

    @PostMapping("/upload")
    public ResponseEntity<?> uploadRecord(@RequestParam("file") MultipartFile file, Authentication auth) {
        User user = getUser(auth);

        try {
            // Create upload directory
            Path uploadPath = Paths.get(uploadDir);
            if (!Files.exists(uploadPath)) {
                Files.createDirectories(uploadPath);
            }

            // Save file with unique name
            String originalName = file.getOriginalFilename();
            String uniqueName = UUID.randomUUID() + "_" + originalName;
            Path filePath = uploadPath.resolve(uniqueName);
            Files.copy(file.getInputStream(), filePath, StandardCopyOption.REPLACE_EXISTING);

            MedicalRecord record = MedicalRecord.builder()
                    .patient(user)
                    .fileName(originalName)
                    .fileType(file.getContentType())
                    .filePath(filePath.toString())
                    .uploadedAt(LocalDateTime.now())
                    .build();

            recordRepository.save(record);
            return ResponseEntity.ok("File uploaded successfully");

        } catch (IOException e) {
            return ResponseEntity.status(500).body("File upload failed: " + e.getMessage());
        }
    }

    private User getUser(Authentication auth) {
        return userRepository.findByEmail(auth.getName())
                .orElseThrow(() -> new RuntimeException("User not found"));
    }
    // ── ADD THIS METHOD inside MedicalRecordController.java ────────────────────
// (paste inside the MedicalRecordController class, after the uploadRecord method)

@DeleteMapping("/{id}")
public ResponseEntity<?> deleteRecord(@PathVariable Long id, Authentication auth) {
    User user = getUser(auth);
    MedicalRecord record = recordRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("Record not found"));

    // Only the owner can delete their record
    if (!record.getPatient().getId().equals(user.getId())) {
        return ResponseEntity.status(403).body("Not authorized to delete this record");
    }

    // Delete the physical file from disk too
    try {
        if (record.getFilePath() != null) {
            Files.deleteIfExists(Paths.get(record.getFilePath()));
        }
    } catch (IOException e) {
        // Log but don't fail if file deletion fails
        System.err.println("Could not delete file: " + e.getMessage());
    }

    recordRepository.delete(record);
    return ResponseEntity.ok("Record deleted successfully");
}

}
