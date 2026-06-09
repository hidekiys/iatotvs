package com.fiap.iatotvs.domain.repository;

import com.fiap.iatotvs.domain.entity.Transcricao;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface TranscricaoRepository extends JpaRepository<Transcricao, Long> {
    List<Transcricao> findByIdMeetingOrderByOrdemAsc(String idMeeting);
}
