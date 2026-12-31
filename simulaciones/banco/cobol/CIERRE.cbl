       IDENTIFICATION DIVISION.
       PROGRAM-ID. CIERRE.
      * BANCO DEL CERRO, S.A. (FICTICIO)
      * CIERRE DE MES: INTERESES, RETENCION, COMISION Y REPORTE.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT MAESTRO  ASSIGN TO "MAESTRO"
               ORGANIZATION SEQUENTIAL.
           SELECT NUEVO    ASSIGN TO "NUEVO"
               ORGANIZATION SEQUENTIAL.
           SELECT REPORTE  ASSIGN TO "REPORTE"
               ORGANIZATION LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  MAESTRO.
           COPY "CUENTA.cpy".
       FD  NUEVO.
       01  NUE-REG               PIC X(73).
       FD  REPORTE.
       01  REP-REG               PIC X(80).
       WORKING-STORAGE SECTION.
       01  WS-PARAMETROS.
           05  WS-HOY-AA         PIC 99.
           05  WS-HOY-MM         PIC 99.
           05  WS-HOY-DD         PIC 99.
           05  WS-DIAS           PIC 99.
       01  WS-FIN                PIC X VALUE "N".
       01  WS-ANTIGUEDAD         PIC 99.
       01  WS-TASA               PIC 99V9(4).
       01  WS-PROMEDIO           PIC S9(9)V99.
       01  WS-INTERES            PIC S9(7)V99.
       01  WS-RETENCION          PIC S9(7)V99.
       01  WS-COMISION           PIC 9(5)V99.
       01  WS-TOT-INTERES        PIC 9(7)V99 VALUE 0.
       01  WS-TOT-RETENCION      PIC 9(7)V99 VALUE 0.
       01  WS-TOT-COMISION       PIC 9(4)V99 VALUE 0.
       01  WS-TOT-SALDO          PIC S9(11)V99 VALUE 0.
       01  LINEA.
           05  L-CUENTA          PIC 9(8).
           05  FILLER            PIC X VALUE SPACE.
           05  L-PROMEDIO        PIC ZZZ,ZZZ,ZZ9.99-.
           05  L-INTERES         PIC Z,ZZZ,ZZ9.99-.
           05  L-RETENCION       PIC Z,ZZZ,ZZ9.99-.
           05  L-COMISION        PIC ZZ,ZZ9.99.
           05  L-SALDO           PIC ZZZ,ZZZ,ZZ9.99-.
       01  TOTAL-1.
           05  FILLER            PIC X(12) VALUE "INTERES".
           05  T-INTERES         PIC Z,ZZZ,ZZ9.99.
       01  TOTAL-2.
           05  FILLER            PIC X(12) VALUE "RETENCION".
           05  T-RETENCION       PIC Z,ZZZ,ZZ9.99.
       01  TOTAL-3.
           05  FILLER            PIC X(12) VALUE "COMISION".
           05  T-COMISION        PIC Z,ZZZ,ZZ9.99.
       01  TOTAL-4.
           05  FILLER            PIC X(12) VALUE "SALDO".
           05  T-SALDO           PIC ZZ,ZZZ,ZZZ,ZZ9.99-.
       PROCEDURE DIVISION.
       0000-PRINCIPAL.
           ACCEPT WS-PARAMETROS FROM COMMAND-LINE.
           OPEN INPUT MAESTRO OUTPUT NUEVO REPORTE.
           PERFORM 1000-CUENTA UNTIL WS-FIN = "S".
           MOVE WS-TOT-INTERES   TO T-INTERES.
           MOVE WS-TOT-RETENCION TO T-RETENCION.
           MOVE WS-TOT-COMISION  TO T-COMISION.
           MOVE WS-TOT-SALDO     TO T-SALDO.
           WRITE REP-REG FROM TOTAL-1.
           WRITE REP-REG FROM TOTAL-2.
           WRITE REP-REG FROM TOTAL-3.
           WRITE REP-REG FROM TOTAL-4.
           CLOSE MAESTRO NUEVO REPORTE.
           STOP RUN.
       1000-CUENTA.
           READ MAESTRO
               AT END MOVE "S" TO WS-FIN
               NOT AT END PERFORM 1100-PROCESA
           END-READ.
       1100-PROCESA.
           MOVE 0 TO WS-INTERES WS-RETENCION WS-COMISION.
           COMPUTE WS-PROMEDIO = CTA-ACUMULADO / WS-DIAS.
           IF ESTA-ACTIVA
               IF ES-AHORRO
                   PERFORM 2000-INTERES
               END-IF
               IF ES-CHEQUES
                   PERFORM 3000-COMISION
               END-IF
           END-IF.
           COMPUTE CTA-SALDO =
               CTA-SALDO + WS-INTERES - WS-RETENCION - WS-COMISION.
           ADD WS-INTERES   TO WS-TOT-INTERES.
           ADD WS-RETENCION TO WS-TOT-RETENCION.
           ADD WS-COMISION  TO WS-TOT-COMISION.
           ADD CTA-SALDO    TO WS-TOT-SALDO.
           MOVE CTA-NUMERO   TO L-CUENTA.
           MOVE WS-PROMEDIO  TO L-PROMEDIO.
           MOVE WS-INTERES   TO L-INTERES.
           MOVE WS-RETENCION TO L-RETENCION.
           MOVE WS-COMISION  TO L-COMISION.
           MOVE CTA-SALDO    TO L-SALDO.
           WRITE REP-REG FROM LINEA.
           MOVE 0 TO CTA-ACUMULADO.
           WRITE NUE-REG FROM CTA-REG.
       2000-INTERES.
      * PREMIO DE 0.25 PUNTOS CON MAS DE 10 ANIOS DE ANTIGUEDAD
           MOVE AHO-TASA TO WS-TASA.
           COMPUTE WS-ANTIGUEDAD = WS-HOY-AA - APE-AA.
           IF WS-ANTIGUEDAD > 10
               ADD 0.25 TO WS-TASA
           END-IF.
           COMPUTE WS-INTERES ROUNDED =
               WS-PROMEDIO * WS-TASA * WS-DIAS / 36000.
           COMPUTE WS-RETENCION = WS-INTERES * 0.20.
       3000-COMISION.
      * 75.50 MAS IVA SI EL PROMEDIO NO LLEGA A 2,000
           IF WS-PROMEDIO < 2000
               COMPUTE WS-COMISION ROUNDED = 75.55 * 1.16
           END-IF.
