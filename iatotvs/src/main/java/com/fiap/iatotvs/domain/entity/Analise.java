package com.fiap.iatotvs.domain.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "TB_ANALISE")
@Getter @Setter @NoArgsConstructor
public class Analise {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "ID_ANALISE")
    private Long id;

    @OneToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "ID_REUNIAO", nullable = false, unique = true)
    private Reuniao reuniao;

    @Column(name = "ID_MEETING", nullable = false, length = 20)
    private String idMeeting;

    @Column(name = "DT_ANALISE")
    private LocalDateTime dtAnalise;

    @Column(name = "VERSAO_MODELO", length = 50)
    private String versaoModelo;

    @Column(name = "SCORE_GATILHO_COMPRA")
    private Double scoreGatilhoCompra;

    @Column(name = "SCORE_INSATISFACAO")
    private Double scoreInsatisfacao;

    @Column(name = "SCORE_OPORTUNIDADE")
    private Double scoreOportunidade;

    @Lob
    @Column(name = "RESUMO_EXECUTIVO")
    private String resumoExecutivo;

    @Column(name = "STATUS_ANALISE", length = 20)
    private String statusAnalise = "PENDENTE";

    @Column(name = "ERRO_MSG", length = 500)
    private String erroMsg;

    @OneToMany(mappedBy = "analise", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private List<PadraoDetectado> padroes = new ArrayList<>();

    @PrePersist
    private void prePersist() {
        this.dtAnalise = LocalDateTime.now();
    }
}
