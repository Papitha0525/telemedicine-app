package com.telemedicine.repository;

import com.telemedicine.model.MedicalRecord;
import com.telemedicine.model.User;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface MedicalRecordRepository extends JpaRepository<MedicalRecord, Long> {
    List<MedicalRecord> findByPatientOrderByUploadedAtDesc(User patient);
}
