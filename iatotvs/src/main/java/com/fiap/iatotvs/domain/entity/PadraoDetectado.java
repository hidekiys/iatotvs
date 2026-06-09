package com.fiap.iatotvs.domain.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "TB_PADRAO_DETECTADO")
@Getter @Setter @NoArgsConstructor
public class PadraoDetectado {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "ID_PADRAO")
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "ID_ANALISE", nullable = false)
    private Analise analise;

    @Column(name = "ID_REUNIAO", nullable = false)
    private Long idReuniao;

    @Column(name = "ID_TRANSCRICAO")
    private Long idTranscricao;

    @Column(name = "TIPO_PADRAO", nullable = false, length = 30)
    private String tipoPadrao; // GATILHO_COMPRA, INSATISFACAO, OPORTUNIDADE, NEUTRO

    @Lob
    @Column(name = "TEXTO_TRECHO")
    private String textoTrecho;

    @Column(name = "SCORE_CONFIANCA")
    private Double scoreConfianca;

    @Column(name = "LOCUTOR", length = 20)
    private String locutor;

    @Column(name = "ORDEM_NA_CONVERSA")
    private Integer ordemNaConversa;
}
