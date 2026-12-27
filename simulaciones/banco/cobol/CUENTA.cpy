      * REGISTRO DEL MAESTRO DE CUENTAS. 73 BYTES.
       01  CTA-REG.
           05  CTA-NUMERO        PIC 9(8).
           05  CTA-NOMBRE        PIC X(30).
           05  CTA-TIPO          PIC X.
               88  ES-AHORRO         VALUE "A".
               88  ES-CHEQUES        VALUE "C".
               88  ES-NOMINA         VALUE "N".
           05  CTA-ESTADO        PIC X.
               88  ESTA-ACTIVA       VALUE "A".
           05  CTA-SALDO         PIC S9(9)V99  COMP-3.
           05  CTA-ACUMULADO     PIC S9(11)V99 COMP-3.
           05  CTA-APERTURA.
               10  APE-AA        PIC 99.
               10  APE-MM        PIC 99.
               10  APE-DD        PIC 99.
           05  CTA-ULT-MOV       PIC 9(6).
           05  CTA-DATOS         PIC X(8).
           05  CTA-AHORRO  REDEFINES CTA-DATOS.
               10  AHO-TASA      PIC 99V9(4).
               10  FILLER        PIC XX.
           05  CTA-CHEQUES REDEFINES CTA-DATOS.
               10  CHE-LINEA     PIC 9(7).
               10  FILLER        PIC X.
           05  CTA-NOMINA  REDEFINES CTA-DATOS.
               10  NOM-EMPRESA   PIC 9(4).
               10  FILLER        PIC X(4).
