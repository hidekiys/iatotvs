package com.fiap.iatotvs.application.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class AnaliseDTO {
    private String statusAnalise;
    private LocalDateTime dtAnalise;
    private String versaoModelo;
    private Double scoreGatilhoCompra;
    private Double scoreInsatisfacao;
    private Double scoreOportunidade;
    private String resumoExecutivo;
    private List<PadraoDTO> padroes;
}
