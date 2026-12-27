       IDENTIFICATION DIVISION.
       PROGRAM-ID. MOVDIA.
      * BANCO DEL CERRO, S.A. (FICTICIO)
      * APLICA LOS MOVIMIENTOS DEL DIA Y ACUMULA EL SALDO DIARIO.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT MAESTRO  ASSIGN TO "MAESTRO"
               ORGANIZATION SEQUENTIAL.
           SELECT NUEVO    ASSIGN TO "NUEVO"
               ORGANIZATION SEQUENTIAL.
           SELECT MOVTOS   ASSIGN TO "MOVTOS"
               ORGANIZATION LINE SEQUENTIAL.
           SELECT RECHAZOS ASSIGN TO "RECHAZOS"
               ORGANIZATION LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  MAESTRO.
           COPY "CUENTA.cpy".
       FD  NUEVO.
       01  NUE-REG               PIC X(73).
       FD  MOVTOS.
       01  MOV-REG.
           05  MOV-SECUENCIA     PIC 9(6).
           05  MOV-CUENTA        PIC 9(8).
           05  MOV-TIPO          PIC X.
           05  MOV-IMPORTE       PIC 9(9)V99.
           05  MOV-DESTINO       PIC 9(8).
       FD  RECHAZOS.
       01  REC-REG.
           05  REC-SECUENCIA     PIC 9(6).
           05  FILLER            PIC X VALUE SPACE.
           05  REC-CUENTA        PIC 9(8).
           05  FILLER            PIC X VALUE SPACE.
           05  REC-IMPORTE       PIC ZZZ,ZZZ,ZZ9.99.
           05  FILLER            PIC X VALUE SPACE.
           05  REC-MOTIVO        PIC X(20).
       WORKING-STORAGE SECTION.
       01  WS-FECHA              PIC 9(6).
       01  WS-FIN                PIC X VALUE "N".
       01  WS-CUANTAS            PIC 9(4) COMP VALUE 0.
       01  WS-BUSCA              PIC 9(8).
       01  WS-POS                PIC 9(4) COMP.
       01  WS-ORIGEN             PIC 9(4) COMP.
       01  WS-DISPONIBLE         PIC S9(9)V99 COMP-3.
       01  TABLA.
           05  T-REG  PIC X(73) OCCURS 2000 TIMES.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           ACCEPT WS-FECHA FROM COMMAND-LINE.
           OPEN INPUT MAESTRO MOVTOS OUTPUT NUEVO RECHAZOS.
           PERFORM 1000-CARGA UNTIL WS-FIN = "S".
           MOVE "N" TO WS-FIN.
           PERFORM 2000-MOVIMIENTO UNTIL WS-FIN = "S".
           PERFORM 3000-GRABA VARYING WS-POS FROM 1 BY 1
               UNTIL WS-POS > WS-CUANTAS.
           CLOSE MAESTRO MOVTOS NUEVO RECHAZOS.
           STOP RUN.
       1000-CARGA.
           READ MAESTRO
               AT END MOVE "S" TO WS-FIN
               NOT AT END
                   ADD 1 TO WS-CUANTAS
                   MOVE CTA-REG TO T-REG (WS-CUANTAS)
           END-READ.
       2000-MOVIMIENTO.
           READ MOVTOS
               AT END MOVE "S" TO WS-FIN
               NOT AT END PERFORM 2100-APLICA
           END-READ.
       2100-APLICA.
           MOVE MOV-CUENTA TO WS-BUSCA.
           PERFORM 2900-BUSCA.
           IF WS-POS = 0
               MOVE "CUENTA NO EXISTE" TO REC-MOTIVO
               PERFORM 2800-RECHAZA
           ELSE IF NOT ESTA-ACTIVA
               MOVE "CUENTA NO ACTIVA" TO REC-MOTIVO
               PERFORM 2800-RECHAZA
           ELSE
               EVALUATE MOV-TIPO
                   WHEN "D" PERFORM 2200-DEPOSITO
                   WHEN "R" PERFORM 2300-RETIRO
                   WHEN "T" PERFORM 2400-TRASPASO
                   WHEN OTHER
                       MOVE "TIPO DESCONOCIDO" TO REC-MOTIVO
                       PERFORM 2800-RECHAZA
               END-EVALUATE
           END-IF END-IF.
       2200-DEPOSITO.
           ADD MOV-IMPORTE TO CTA-SALDO.
           MOVE WS-FECHA TO CTA-ULT-MOV.
           MOVE CTA-REG TO T-REG (WS-POS).
       2300-RETIRO.
           PERFORM 2700-DISPONIBLE.
           IF MOV-IMPORTE > WS-DISPONIBLE
               MOVE "FONDOS INSUFICIENTES" TO REC-MOTIVO
               PERFORM 2800-RECHAZA
           ELSE
               SUBTRACT MOV-IMPORTE FROM CTA-SALDO
               MOVE WS-FECHA TO CTA-ULT-MOV
               MOVE CTA-REG TO T-REG (WS-POS)
           END-IF.
       2400-TRASPASO.
           PERFORM 2700-DISPONIBLE.
           IF MOV-IMPORTE > WS-DISPONIBLE
               MOVE "FONDOS INSUFICIENTES" TO REC-MOTIVO
               PERFORM 2800-RECHAZA
           ELSE
               SUBTRACT MOV-IMPORTE FROM CTA-SALDO
               MOVE WS-FECHA TO CTA-ULT-MOV
               MOVE CTA-REG TO T-REG (WS-POS)
               MOVE MOV-DESTINO TO WS-BUSCA
               PERFORM 2900-BUSCA
               IF WS-POS = 0 OR NOT ESTA-ACTIVA
                   MOVE "DESTINO INVALIDO" TO REC-MOTIVO
                   PERFORM 2800-RECHAZA
               ELSE
                   ADD MOV-IMPORTE TO CTA-SALDO
                   MOVE CTA-REG TO T-REG (WS-POS)
               END-IF
           END-IF.
       2700-DISPONIBLE.
           MOVE CTA-SALDO TO WS-DISPONIBLE.
           IF ES-CHEQUES
               ADD CHE-LINEA TO WS-DISPONIBLE
           END-IF.
       2800-RECHAZA.
           MOVE MOV-SECUENCIA TO REC-SECUENCIA.
           MOVE MOV-CUENTA TO REC-CUENTA.
           MOVE MOV-IMPORTE TO REC-IMPORTE.
           MOVE SPACE TO REC-REG (7:1) REC-REG (16:1) REC-REG (31:1).
           WRITE REC-REG.
       2900-BUSCA.
           PERFORM VARYING WS-POS FROM 1 BY 1
               UNTIL WS-POS > WS-CUANTAS
                  OR T-REG (WS-POS) (1:8) = WS-BUSCA
               CONTINUE
           END-PERFORM.
           IF WS-POS > WS-CUANTAS
               MOVE 0 TO WS-POS
           ELSE
               MOVE T-REG (WS-POS) TO CTA-REG
           END-IF.
       3000-GRABA.
           MOVE T-REG (WS-POS) TO CTA-REG.
           ADD CTA-SALDO TO CTA-ACUMULADO.
           WRITE NUE-REG FROM CTA-REG.
