package com.fiap.iatotvs.domain.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "TB_TRANSCRICAO")
@Getter @Setter @NoArgsConstructor
public class Transcricao {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "ID_TRANSCRICAO")
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "ID_REUNIAO", nullable = false)
    private Reuniao reuniao;

    @Column(name = "ID_MEETING", nullable = false, length = 20)
    private String idMeeting;

    @Column(name = "ORDEM", nullable = false)
    private Integer ordem;

    @Column(name = "LOCUTOR", length = 20)
    private String locutor;

    @Lob
    @Column(name = "TEXTO", nullable = false)
    private String texto;
}
