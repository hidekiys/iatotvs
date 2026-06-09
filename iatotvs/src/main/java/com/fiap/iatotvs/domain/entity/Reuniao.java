package com.fiap.iatotvs.domain.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "TB_REUNIAO")
@Getter @Setter @NoArgsConstructor
public class Reuniao {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "ID_REUNIAO")
    private Long id;

    @Column(name = "ID_MEETING", nullable = false, unique = true, length = 20)
    private String idMeeting;

    @Column(name = "DT_MEETING", nullable = false)
    private LocalDateTime dtMeeting;

    @Column(name = "FORMATO_MEETING", length = 20)
    private String formatoMeeting;

    @Column(name = "ID_STATUS_MEETING")
    private Integer idStatusMeeting;

    @Column(name = "STATUS_MEETING", length = 20)
    private String statusMeeting;

    @Column(name = "DURACAO_MEETING", length = 10)
    private String duracaoMeeting;

    @Column(name = "CODT", length = 20)
    private String codt;

    @Column(name = "TP_RECURSO", length = 20)
    private String tpRecurso;

    @Column(name = "FLG_EXTERNO")
    private Integer flgExterno;

    @Column(name = "DT_CRIACAO")
    private LocalDateTime dtCriacao;

    @Column(name = "UF", length = 2)
    private String uf;

    @Column(name = "CNAE", length = 10)
    private String cnae;

    @Column(name = "NOME_UNIDADE", length = 100)
    private String nomeUnidade;

    @Column(name = "NOME_SEGMENTO", length = 100)
    private String nomeSegmento;

    @Column(name = "FAIXA_FATURAMENTO", length = 20)
    private String faixaFaturamento;

    @Column(name = "DT_ULTIMA_PESQUISA")
    private LocalDateTime dtUltimaPesquisa;

    @Column(name = "NOTA_NPS")
    private Integer notaNps;

    @Column(name = "DT_INGESTAO")
    private LocalDateTime dtIngestao;

    @OneToMany(mappedBy = "reuniao", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    @OrderBy("ordem ASC")
    private List<Transcricao> transcricoes = new ArrayList<>();

    @OneToOne(mappedBy = "reuniao", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private Analise analise;

    @PrePersist
    private void prePersist() {
        this.dtIngestao = LocalDateTime.now();
    }
}
