package com.fiap.iatotvs.application.service;

import com.fiap.iatotvs.application.dto.*;
import com.fiap.iatotvs.domain.entity.*;
import com.fiap.iatotvs.domain.repository.*;
import com.fiap.iatotvs.infrastructure.client.PythonAnaliseClient;
import com.opencsv.exceptions.CsvException;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ReuniaoService {

    private final TranscricaoParserService parserService;
    private final ReuniaoRepository reuniaoRepository;
    private final AnaliseRepository analiseRepository;
    private final PythonAnaliseClient pythonClient;

    @Transactional
    public List<String> ingerirArquivo(MultipartFile arquivo) throws IOException, CsvException {
        List<Reuniao> reunioes = parserService.parsearArquivo(arquivo);

        return reunioes.stream()
                .filter(r -> !reuniaoRepository.existsByIdMeeting(r.getIdMeeting()))
                .map(r -> {
                    reuniaoRepository.save(r);
                    return r.getIdMeeting();
                })
                .collect(Collectors.toList());
    }

    @Transactional(readOnly = true)
    public List<ReuniaoDTO> listarTodas() {
        return reuniaoRepository.findAll().stream()
                .map(this::toDTO)
                .collect(Collectors.toList());
    }

    @Transactional(readOnly = true)
    public ReuniaoDTO buscarPorIdMeeting(String idMeeting) {
        Reuniao reuniao = reuniaoRepository.findByIdMeeting(idMeeting)
                .orElseThrow(() -> new RuntimeException("Reunião não encontrada: " + idMeeting));
        return toDTO(reuniao);
    }

    @Transactional
    public void deletarReunioes (List<String> idsMeeting) {
        long quantidadeEncontrada = reuniaoRepository.countByIdMeetingIn(idsMeeting);

        if (quantidadeEncontrada != idsMeeting.size()) {
            throw new RuntimeException("Uma ou mais reuniões não foram encontradas para exclusão.");
        }

// 2. Se passou na validação, deleta com segurança
        reuniaoRepository.deleteAllByIdMeetingIn(idsMeeting);
    }


    @Transactional
    public AnaliseDTO analisarReuniao(String idMeeting) {
        Reuniao reuniao = reuniaoRepository.findByIdMeeting(idMeeting)
                .orElseThrow(() -> new RuntimeException("Reunião não encontrada: " + idMeeting));

        Analise analise = analiseRepository.findByIdMeeting(idMeeting)
                .orElseGet(() -> {
                    Analise nova = new Analise();
                    nova.setReuniao(reuniao);
                    nova.setIdMeeting(idMeeting);
                    return nova;
                });

        analise.setStatusAnalise("PROCESSANDO");
        analiseRepository.save(analise);

        try {
            AnaliseDTO resultado = pythonClient.analisar(reuniao);
            aplicarResultado(analise, resultado);
            analise.setStatusAnalise("CONCLUIDA");
        } catch (Exception e) {
            analise.setStatusAnalise("ERRO");
            analise.setErroMsg(e.getMessage());
        }

        analiseRepository.save(analise);
        return toAnaliseDTO(analise);
    }

    private void aplicarResultado(Analise analise, AnaliseDTO dto) {
        analise.setVersaoModelo(dto.getVersaoModelo());
        analise.setScoreGatilhoCompra(dto.getScoreGatilhoCompra());
        analise.setScoreInsatisfacao(dto.getScoreInsatisfacao());
        analise.setScoreOportunidade(dto.getScoreOportunidade());
        analise.setResumoExecutivo(dto.getResumoExecutivo());

        if (dto.getPadroes() != null) {
            List<PadraoDetectado> padroes = dto.getPadroes().stream().map(p -> {
                PadraoDetectado pd = new PadraoDetectado();
                pd.setAnalise(analise);
                pd.setIdReuniao(analise.getReuniao().getId());
                pd.setTipoPadrao(p.getTipoPadrao());
                pd.setTextoTrecho(p.getTextoTrecho());
                pd.setScoreConfianca(p.getScoreConfianca());
                pd.setLocutor(p.getLocutor());
                pd.setOrdemNaConversa(p.getOrdemNaConversa());
                return pd;
            }).collect(Collectors.toList());
            analise.getPadroes().clear();
            analise.getPadroes().addAll(padroes);
        }
    }

    private ReuniaoDTO toDTO(Reuniao r) {
        ReuniaoDTO dto = new ReuniaoDTO();
        dto.setId(r.getId());
        dto.setIdMeeting(r.getIdMeeting());
        dto.setDtMeeting(r.getDtMeeting());
        dto.setFormatoMeeting(r.getFormatoMeeting());
        dto.setStatusMeeting(r.getStatusMeeting());
        dto.setDuracaoMeeting(r.getDuracaoMeeting());
        dto.setCodt(r.getCodt());
        dto.setTpRecurso(r.getTpRecurso());
        dto.setFlgExterno(r.getFlgExterno() != null && r.getFlgExterno() == 1);
        dto.setUf(r.getUf());
        dto.setCnae(r.getCnae());
        dto.setNomeUnidade(r.getNomeUnidade());
        dto.setNomeSegmento(r.getNomeSegmento());
        dto.setFaixaFaturamento(r.getFaixaFaturamento());
        dto.setNotaNps(r.getNotaNps());
        dto.setDtIngestao(r.getDtIngestao());

        dto.setTranscricao(r.getTranscricoes().stream().map(t -> {
            TurnoDTO turno = new TurnoDTO();
            turno.setOrdem(t.getOrdem());
            turno.setLocutor(t.getLocutor());
            turno.setTexto(t.getTexto());
            return turno;
        }).collect(Collectors.toList()));

        if (r.getAnalise() != null) {
            dto.setAnalise(toAnaliseDTO(r.getAnalise()));
        }
        return dto;
    }

    private AnaliseDTO toAnaliseDTO(Analise a) {
        AnaliseDTO dto = new AnaliseDTO();
        dto.setStatusAnalise(a.getStatusAnalise());
        dto.setDtAnalise(a.getDtAnalise());
        dto.setVersaoModelo(a.getVersaoModelo());
        dto.setScoreGatilhoCompra(a.getScoreGatilhoCompra());
        dto.setScoreInsatisfacao(a.getScoreInsatisfacao());
        dto.setScoreOportunidade(a.getScoreOportunidade());
        dto.setResumoExecutivo(a.getResumoExecutivo());

        dto.setPadroes(a.getPadroes().stream().map(p -> {
            PadraoDTO pd = new PadraoDTO();
            pd.setTipoPadrao(p.getTipoPadrao());
            pd.setTextoTrecho(p.getTextoTrecho());
            pd.setScoreConfianca(p.getScoreConfianca());
            pd.setLocutor(p.getLocutor());
            pd.setOrdemNaConversa(p.getOrdemNaConversa());
            return pd;
        }).collect(Collectors.toList()));

        return dto;
    }
}
