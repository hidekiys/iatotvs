package com.fiap.iatotvs.infrastructure.controller;

import com.fiap.iatotvs.application.dto.AnaliseDTO;
import com.fiap.iatotvs.application.dto.ReuniaoDTO;
import com.fiap.iatotvs.application.service.ReuniaoService;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
@CrossOrigin(origins = "*")
public class ReuniaoController {

    private final ReuniaoService reuniaoService;

    // Lista todas as reuniões salvas no banco
    @GetMapping("/reunioes")
    public ResponseEntity<List<ReuniaoDTO>> listarReunioes() {
        return ResponseEntity.ok(reuniaoService.listarTodas());
    }

    // Upload CSV ou JSON com uma ou múltiplas reuniões
    @PostMapping("/transcricao")
    public ResponseEntity<Map<String, Object>> uploadTranscricao(
            @RequestParam("arquivo") MultipartFile arquivo) {
        try {
            List<String> idsIngeridos = reuniaoService.ingerirArquivo(arquivo);
            return ResponseEntity.ok(Map.of(
                    "status", "ok",
                    "reunioesIngeridas", idsIngeridos.size(),
                    "ids", idsIngeridos
            ));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("erro", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("erro", e.getMessage()));
        }
    }

    // Busca reunião com transcrição e análise (se existir)
    @GetMapping("/reuniao/{idMeeting}")
    public ResponseEntity<ReuniaoDTO> buscarReuniao(@PathVariable String idMeeting) {
        try {
            return ResponseEntity.ok(reuniaoService.buscarPorIdMeeting(idMeeting));
        } catch (RuntimeException e) {
            return ResponseEntity.notFound().build();
        }
    }

    // Dispara análise de IA para uma reunião
    @GetMapping("/analisar/{idMeeting}")
    public ResponseEntity<AnaliseDTO> analisarReuniao(@PathVariable String idMeeting) {
        try {
            return ResponseEntity.ok(reuniaoService.analisarReuniao(idMeeting));
        } catch (RuntimeException e) {
            return ResponseEntity.notFound().build();
        }
    }

    @DeleteMapping("/deletar")
    public ResponseEntity<Void> deletarReunioes(@RequestBody List<String> idsMeeting) {
        try {
            reuniaoService.deletarReunioes(idsMeeting);
            return ResponseEntity.noContent().build();
        } catch (RuntimeException e) {
            return ResponseEntity.notFound().build();
        }
    }
}
