package com.fiap.iatotvs.domain.repository;

import com.fiap.iatotvs.domain.entity.Analise;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface AnaliseRepository extends JpaRepository<Analise, Long> {
    Optional<Analise> findByIdMeeting(String idMeeting);
}
