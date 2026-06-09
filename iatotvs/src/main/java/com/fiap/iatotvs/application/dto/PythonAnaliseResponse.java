package com.fiap.iatotvs.application.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

import java.util.List;

/**
 * DTO exclusivo para deserializar a resposta do Python (snake_case).
 * NÃO usar para responder ao front-end.
 */
@Data
public class PythonAnaliseResponse {

    @JsonProperty("status_analise")
    private String statusAnalise;

    @JsonProperty("versao_modelo")
    private String versaoModelo;

    @JsonProperty("score_gatilho_compra")
    private Double scoreGatilhoCompra;

    @JsonProperty("score_insatisfacao")
    private Double scoreInsatisfacao;

    @JsonProperty("score_oportunidade")
    private Double scoreOportunidade;

    @JsonProperty("resumo_executivo")
    private String resumoExecutivo;

    @JsonProperty("padroes")
    private List<PythonPadraoItem> padroes;

    @Data
    public static class PythonPadraoItem {
        @JsonProperty("tipo_padrao")
        private String tipoPadrao;

        @JsonProperty("texto_trecho")
        private String textoTrecho;

        @JsonProperty("score_confianca")
        private Double scoreConfianca;

        @JsonProperty("locutor")
        private String locutor;

        @JsonProperty("ordem_na_conversa")
        private Integer ordemNaConversa;
    }
}
