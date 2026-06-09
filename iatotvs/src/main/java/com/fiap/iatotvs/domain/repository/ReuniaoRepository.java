package com.fiap.iatotvs.domain.repository;

import com.fiap.iatotvs.domain.entity.Reuniao;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface ReuniaoRepository extends JpaRepository<Reuniao, Long> {
    Optional<Reuniao> findByIdMeeting(String idMeeting);
    boolean existsByIdMeeting(String idMeeting);
    void deleteAllByIdMeetingIn(List<String> idMeeting);
    long countByIdMeetingIn(List<String> idMeeting);
}
