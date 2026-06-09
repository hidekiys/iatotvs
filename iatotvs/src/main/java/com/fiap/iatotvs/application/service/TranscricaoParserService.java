package com.fiap.iatotvs.application.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fiap.iatotvs.domain.entity.Reuniao;
import com.fiap.iatotvs.domain.entity.Transcricao;
import com.opencsv.CSVReader;
import com.opencsv.exceptions.CsvException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

@Service
@RequiredArgsConstructor
public class TranscricaoParserService {

    private final ObjectMapper objectMapper;

    private static final DateTimeFormatter DT_FORMATTER =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    private static final Pattern LOCUTOR_PATTERN =
            Pattern.compile("\\[([^\\]]+)\\]:\\s*(.+?)(?=\\[|$)", Pattern.DOTALL);

    public List<Reuniao> parsearArquivo(MultipartFile arquivo) throws IOException, CsvException {
        String nomeArquivo = arquivo.getOriginalFilename();
        if (nomeArquivo == null) throw new IllegalArgumentException("Nome do arquivo inválido");

        if (nomeArquivo.endsWith(".csv")) {
            return parsearCsv(arquivo);
        } else if (nomeArquivo.endsWith(".json")) {
            return parsearJson(arquivo);
        }
        throw new IllegalArgumentException("Formato não suportado. Use CSV ou JSON.");
    }

    private List<Reuniao> parsearCsv(MultipartFile arquivo) throws IOException, CsvException {
        List<Reuniao> reunioes = new ArrayList<>();

        try (CSVReader reader = new CSVReader(
                new InputStreamReader(arquivo.getInputStream(), StandardCharsets.UTF_8))) {

            List<String[]> linhas = reader.readAll();
            if (linhas.isEmpty()) return reunioes;

            String[] cabecalho = linhas.get(0);

            for (int i = 1; i < linhas.size(); i++) {
                String[] cols = linhas.get(i);
                if (cols.length < cabecalho.length) continue;

                Reuniao reuniao = montarReuniao(
                        get(cols, cabecalho, "ID_MEETING"),
                        get(cols, cabecalho, "DT_MEETING"),
                        get(cols, cabecalho, "FORMATO_MEETING"),
                        get(cols, cabecalho, "ID_STATUS_MEETING"),
                        get(cols, cabecalho, "STATUS_MEETING"),
                        get(cols, cabecalho, "DURACAO_MEETING"),
                        get(cols, cabecalho, "CODT"),
                        get(cols, cabecalho, "TP_RECURSO"),
                        get(cols, cabecalho, "FLG_EXTERNO"),
                        get(cols, cabecalho, "DT_CRIACAO"),
                        get(cols, cabecalho, "UF"),
                        get(cols, cabecalho, "CNAE"),
                        get(cols, cabecalho, "NOME_UNIDADE"),
                        get(cols, cabecalho, "NOME_SEGMENTO"),
                        get(cols, cabecalho, "FAIXA_FATURAMENTO_CLIENTE"),
                        get(cols, cabecalho, "DT_ULTIMA_PESQUISA"),
                        get(cols, cabecalho, "NOTA_NPS"),
                        get(cols, cabecalho, "ANON_TRANSCRICAO")
                );
                reunioes.add(reuniao);
            }
        }
        return reunioes;
    }

    private List<Reuniao> parsearJson(MultipartFile arquivo) throws IOException {
        List<Reuniao> reunioes = new ArrayList<>();
        JsonNode root = objectMapper.readTree(
                new InputStreamReader(arquivo.getInputStream(), StandardCharsets.UTF_8));

        // Suporta array ou objeto único
        if (root.isArray()) {
            for (JsonNode node : root) {
                reunioes.add(parsearNodeJson(node));
            }
        } else {
            reunioes.add(parsearNodeJson(root));
        }
        return reunioes;
    }

    private Reuniao parsearNodeJson(JsonNode node) {
        return montarReuniao(
                textOf(node, "ID_MEETING"),
                textOf(node, "DT_MEETING"),
                textOf(node, "FORMATO_MEETING"),
                textOf(node, "ID_STATUS_MEETING"),
                textOf(node, "STATUS_MEETING"),
                textOf(node, "DURACAO_MEETING"),
                textOf(node, "CODT"),
                textOf(node, "TP_RECURSO"),
                textOf(node, "FLG_EXTERNO"),
                textOf(node, "DT_CRIACAO"),
                textOf(node, "UF"),
                textOf(node, "CNAE"),
                textOf(node, "NOME_UNIDADE"),
                textOf(node, "NOME_SEGMENTO"),
                textOf(node, "FAIXA_FATURAMENTO_CLIENTE"),
                textOf(node, "DT_ULTIMA_PESQUISA"),
                textOf(node, "NOTA_NPS"),
                textOf(node, "ANON_TRANSCRICAO")
        );
    }

    private Reuniao montarReuniao(
            String idMeeting, String dtMeeting, String formato, String idStatus,
            String status, String duracao, String codt, String tpRecurso,
            String flgExterno, String dtCriacao, String uf, String cnae,
            String nomeUnidade, String nomeSegmento, String faixaFaturamento,
            String dtUltimaPesquisa, String notaNps, String transcricaoRaw) {

        Reuniao reuniao = new Reuniao();
        reuniao.setIdMeeting(idMeeting);
        reuniao.setDtMeeting(parseData(dtMeeting));
        reuniao.setFormatoMeeting(formato);
        reuniao.setIdStatusMeeting(parseIntSafe(idStatus));
        reuniao.setStatusMeeting(status);
        reuniao.setDuracaoMeeting(duracao);
        reuniao.setCodt(codt);
        reuniao.setTpRecurso(tpRecurso);
        reuniao.setFlgExterno("true".equalsIgnoreCase(flgExterno) || "1".equals(flgExterno) ? 1 : 0);
        reuniao.setDtCriacao(parseData(dtCriacao));
        reuniao.setUf(uf);
        reuniao.setCnae(cnae);
        reuniao.setNomeUnidade(nomeUnidade);
        reuniao.setNomeSegmento(nomeSegmento);
        reuniao.setFaixaFaturamento(faixaFaturamento);
        reuniao.setDtUltimaPesquisa(parseData(dtUltimaPesquisa));
        reuniao.setNotaNps(parseIntSafe(notaNps));

        List<Transcricao> turnos = parsearTranscricao(transcricaoRaw, idMeeting, reuniao);
        reuniao.setTranscricoes(turnos);

        return reuniao;
    }

    // Quebra o texto "[LOCUTOR N]: fala\n[LOCUTOR M]: fala" em turnos
    List<Transcricao> parsearTranscricao(String raw, String idMeeting, Reuniao reuniao) {
        List<Transcricao> turnos = new ArrayList<>();
        if (raw == null || raw.isBlank()) return turnos;

        // Limpa encoding corrompido antes de processar
        String texto = raw.replace("\\n", "\n");

        String[] linhas = texto.split("\n");
        Pattern locutorLinha = Pattern.compile("^\\[([^\\]]+)\\]:\\s*(.*)$");

        String locutorAtual = null;
        StringBuilder textoAtual = new StringBuilder();
        int ordem = 0;

        for (String linha : linhas) {
            Matcher m = locutorLinha.matcher(linha.trim());
            if (m.matches()) {
                if (locutorAtual != null && !textoAtual.isEmpty()) {
                    turnos.add(criarTurno(reuniao, idMeeting, ordem++, locutorAtual, textoAtual.toString().trim()));
                }
                locutorAtual = m.group(1).trim();
                textoAtual = new StringBuilder(m.group(2));
            } else if (locutorAtual != null) {
                textoAtual.append(" ").append(linha.trim());
            }
        }

        if (locutorAtual != null && !textoAtual.isEmpty()) {
            turnos.add(criarTurno(reuniao, idMeeting, ordem, locutorAtual, textoAtual.toString().trim()));
        }

        return turnos;
    }

    private Transcricao criarTurno(Reuniao reuniao, String idMeeting, int ordem, String locutor, String texto) {
        Transcricao t = new Transcricao();
        t.setReuniao(reuniao);
        t.setIdMeeting(idMeeting);
        t.setOrdem(ordem);
        t.setLocutor(locutor);
        t.setTexto(texto);
        return t;
    }

    // --- Helpers ---

    private String get(String[] cols, String[] cabecalho, String campo) {
        for (int i = 0; i < cabecalho.length; i++) {
            if (cabecalho[i].equalsIgnoreCase(campo) && i < cols.length) {
                return cols[i];
            }
        }
        return null;
    }

    private String textOf(JsonNode node, String campo) {
        JsonNode n = node.get(campo);
        if (n == null || n.isNull()) return null;
        return n.asText();
    }

    private LocalDateTime parseData(String valor) {
        if (valor == null || valor.isBlank()) return null;
        try {
            return LocalDateTime.parse(valor.trim(), DT_FORMATTER);
        } catch (Exception e) {
            return null;
        }
    }

    private Integer parseIntSafe(String valor) {
        if (valor == null || valor.isBlank()) return null;
        try {
            return Integer.parseInt(valor.trim());
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
