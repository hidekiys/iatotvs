package com.fiap.iatotvs.application.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class ReuniaoDTO {
    private Long id;
    private String idMeeting;
    private LocalDateTime dtMeeting;
    private String formatoMeeting;
    private String statusMeeting;
    private String duracaoMeeting;
    private String codt;
    private String tpRecurso;
    private Boolean flgExterno;
    private String uf;
    private String cnae;
    private String nomeUnidade;
    private String nomeSegmento;
    private String faixaFaturamento;
    private Integer notaNps;
    private LocalDateTime dtIngestao;
    private List<TurnoDTO> transcricao;
    private AnaliseDTO analise;
}
