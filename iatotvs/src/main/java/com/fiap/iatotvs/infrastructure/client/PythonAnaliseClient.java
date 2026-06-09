package com.fiap.iatotvs.infrastructure.client;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fiap.iatotvs.application.dto.AnaliseDTO;
import com.fiap.iatotvs.application.dto.PadraoDTO;
import com.fiap.iatotvs.application.dto.PythonAnaliseResponse;
import com.fiap.iatotvs.domain.entity.Reuniao;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class PythonAnaliseClient {

    @Value("${python.service.url}")
    private String pythonUrl;

    private final ObjectMapper objectMapper;
    private final HttpClient httpClient = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .build();

    public AnaliseDTO analisar(Reuniao reuniao) throws Exception {
        Map<String, Object> payload = montarPayload(reuniao);
        String json = objectMapper.writeValueAsString(payload);

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(pythonUrl + "/analyze"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json))
                .build();

        HttpResponse<String> response = httpClient.send(request,
                HttpResponse.BodyHandlers.ofString());

        if (response.statusCode() != 200) {
            throw new RuntimeException("Python service retornou: " + response.statusCode()
                    + " - " + response.body());
        }

        // Deserializa com snake_case via DTO específico do Python
        PythonAnaliseResponse pythonResp = objectMapper.readValue(
                response.body(), PythonAnaliseResponse.class);

        // Converte para AnaliseDTO (camelCase) que o front entende
        return converter(pythonResp);
    }

    private AnaliseDTO converter(PythonAnaliseResponse p) {
        AnaliseDTO dto = new AnaliseDTO();
        dto.setStatusAnalise(p.getStatusAnalise());
        dto.setVersaoModelo(p.getVersaoModelo());
        dto.setScoreGatilhoCompra(p.getScoreGatilhoCompra());
        dto.setScoreInsatisfacao(p.getScoreInsatisfacao());
        dto.setScoreOportunidade(p.getScoreOportunidade());
        dto.setResumoExecutivo(p.getResumoExecutivo());

        if (p.getPadroes() != null) {
            List<PadraoDTO> padroes = p.getPadroes().stream().map(item -> {
                PadraoDTO pd = new PadraoDTO();
                pd.setTipoPadrao(item.getTipoPadrao());
                pd.setTextoTrecho(item.getTextoTrecho());
                pd.setScoreConfianca(item.getScoreConfianca());
                pd.setLocutor(item.getLocutor());
                pd.setOrdemNaConversa(item.getOrdemNaConversa());
                return pd;
            }).collect(Collectors.toList());
            dto.setPadroes(padroes);
        }
        return dto;
    }

    private Map<String, Object> montarPayload(Reuniao reuniao) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("id_meeting", reuniao.getIdMeeting());
        payload.put("formato", reuniao.getFormatoMeeting());
        payload.put("segmento", reuniao.getNomeSegmento());
        payload.put("uf", reuniao.getUf());
        payload.put("nota_nps", reuniao.getNotaNps());
        payload.put("faixa_faturamento", reuniao.getFaixaFaturamento());

        List<Map<String, Object>> turnos = reuniao.getTranscricoes().stream()
                .map(t -> {
                    Map<String, Object> turno = new LinkedHashMap<>();
                    turno.put("ordem", t.getOrdem());
                    turno.put("locutor", t.getLocutor());
                    turno.put("texto", t.getTexto());
                    return turno;
                })
                .collect(Collectors.toList());

        payload.put("transcricao", turnos);
        return payload;
    }
}
