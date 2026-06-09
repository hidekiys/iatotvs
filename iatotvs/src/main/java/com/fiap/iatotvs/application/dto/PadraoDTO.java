package com.fiap.iatotvs.application.dto;

import lombok.Data;

@Data
public class PadraoDTO {
    private String tipoPadrao;
    private String textoTrecho;
    private Double scoreConfianca;
    private String locutor;
    private Integer ordemNaConversa;
}
