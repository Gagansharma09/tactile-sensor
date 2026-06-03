// ============================================================
// PHASE 1 — PIEZOELECTRIC SENSOR ARRAY DATA COLLECTION
// 4-channel, 2×2 array, Wheatstone bridge + INA128
// ESP32 → UART → Jupyter
//
// CSV format: timestamp_ms,ch1,ch2,ch3,ch4,true_x,true_y,force_g,rep_id
// true_x, true_y, force_g, rep_id are set by the operator
// via Serial commands before each collection session.
// ============================================================

// ============================================================
// ADC CHANNEL PINS  (ADC1 only — ADC2 conflicts with WiFi)
// ============================================================
#define CH1_PIN   32    // ADC1_CH4
#define CH2_PIN   33    // ADC1_CH5
#define CH3_PIN   34    // ADC1_CH6  (input only)
#define CH4_PIN   35    // ADC1_CH7  (input only)

// ============================================================
// SAMPLING CONFIG
// ============================================================
#define SAMPLE_RATE_HZ   100
#define SAMPLE_PERIOD_MS (1000 / SAMPLE_RATE_HZ)   // 10 ms
#define AVG_WINDOW       4     // hardware averaging per sample

// ============================================================
// LABEL STATE  (set by operator via Serial commands)
// ============================================================
float  true_x     = 0.0;
float  true_y     = 0.0;
int    force_g    = 0;
int    rep_id     = 0;
bool   collecting = false;

// ============================================================
// BASELINE R0  (measured once at startup with no load)
// ============================================================
int baseline[4] = {0, 0, 0, 0};
const int BASELINE_SAMPLES = 200;

// ============================================================
// SETUP
// ============================================================

void setup()
{
    Serial.begin(115200);

    // Disable WiFi and Bluetooth — critical for clean ADC1 readings
    WiFi.mode(WIFI_OFF);
    btStop();

    delay(100);

    Serial.println();
    Serial.println("============================================");
    Serial.println("PHASE 1 — PIEZOELECTRIC DATA COLLECTION");
    Serial.println("============================================");
    Serial.println("Commands:");
    Serial.println("  X<val>   set true_x (mm)      e.g. X8.0");
    Serial.println("  Y<val>   set true_y (mm)      e.g. Y12.0");
    Serial.println("  F<val>   set force_g           e.g. F100");
    Serial.println("  R<val>   set rep_id            e.g. R3");
    Serial.println("  START    begin collecting");
    Serial.println("  STOP     stop collecting");
    Serial.println("  STATUS   print current labels");
    Serial.println("  BASELINE recalibrate baseline");
    Serial.println("============================================");

    calibrateBaseline();
}

// ============================================================
// BASELINE CALIBRATION
// ============================================================

void calibrateBaseline()
{
    Serial.println("[BASELINE] Calibrating — ensure NO load on sensors...");
    delay(1000);

    long acc[4] = {0, 0, 0, 0};
    int pins[4] = {CH1_PIN, CH2_PIN, CH3_PIN, CH4_PIN};

    for (int s = 0; s < BASELINE_SAMPLES; s++)
    {
        for (int c = 0; c < 4; c++)
            acc[c] += analogRead(pins[c]);
        delay(5);
    }

    for (int c = 0; c < 4; c++)
    {
        baseline[c] = (int)(acc[c] / BASELINE_SAMPLES);
        Serial.print("[BASELINE] CH");
        Serial.print(c + 1);
        Serial.print(" R0 = ");
        Serial.println(baseline[c]);
    }

    Serial.println("[BASELINE] Done.");
}

// ============================================================
// READ 4 CHANNELS WITH HARDWARE AVERAGING
// ============================================================

void readChannels(int raw[4])
{
    int pins[4] = {CH1_PIN, CH2_PIN, CH3_PIN, CH4_PIN};
    long acc[4] = {0, 0, 0, 0};

    for (int a = 0; a < AVG_WINDOW; a++)
        for (int c = 0; c < 4; c++)
            acc[c] += analogRead(pins[c]);

    for (int c = 0; c < 4; c++)
        raw[c] = (int)(acc[c] / AVG_WINDOW);
}

// ============================================================
// SERIAL COMMAND PARSER
// ============================================================

String cmd_buf = "";

void parseCommands()
{
    while (Serial.available())
    {
        char c = (char)Serial.read();

        if (c == '\n' || c == '\r')
        {
            cmd_buf.trim();

            if (cmd_buf.length() == 0)
            {
                cmd_buf = "";
                return;
            }

            if (cmd_buf == "START")
            {
                collecting = true;
                Serial.println("[INFO] Collection STARTED");
                Serial.println("timestamp_ms,ch1,ch2,ch3,ch4,dR1R0,dR2R0,dR3R0,dR4R0,true_x,true_y,force_g,rep_id");
            }
            else if (cmd_buf == "STOP")
            {
                collecting = false;
                Serial.println("[INFO] Collection STOPPED");
            }
            else if (cmd_buf == "BASELINE")
            {
                collecting = false;
                calibrateBaseline();
            }
            else if (cmd_buf == "STATUS")
            {
                Serial.print("[STATUS] X="); Serial.print(true_x);
                Serial.print(" Y="); Serial.print(true_y);
                Serial.print(" F="); Serial.print(force_g);
                Serial.print(" R="); Serial.print(rep_id);
                Serial.print(" collecting="); Serial.println(collecting);
            }
            else if (cmd_buf.startsWith("X"))
                true_x = cmd_buf.substring(1).toFloat();
            else if (cmd_buf.startsWith("Y"))
                true_y = cmd_buf.substring(1).toFloat();
            else if (cmd_buf.startsWith("F"))
                force_g = cmd_buf.substring(1).toInt();
            else if (cmd_buf.startsWith("R"))
                rep_id = cmd_buf.substring(1).toInt();
            else
                Serial.println("[WARN] Unknown command: " + cmd_buf);

            cmd_buf = "";
        }
        else
        {
            cmd_buf += c;
        }
    }
}

// ============================================================
// MAIN LOOP
// ============================================================

void loop()
{
    unsigned long t0 = millis();

    parseCommands();

    if (collecting)
    {
        int raw[4];
        readChannels(raw);

        // Compute ΔR/R0 as scaled integer (×10000 for fixed-point)
        // ΔR/R0 = (raw - baseline) / baseline
        float dRR[4];
        for (int c = 0; c < 4; c++)
            dRR[c] = (float)(raw[c] - baseline[c]) / (float)baseline[c];

        // CSV output
        Serial.print(millis()); Serial.print(",");
        Serial.print(raw[0]);   Serial.print(",");
        Serial.print(raw[1]);   Serial.print(",");
        Serial.print(raw[2]);   Serial.print(",");
        Serial.print(raw[3]);   Serial.print(",");
        Serial.print(dRR[0], 5); Serial.print(",");
        Serial.print(dRR[1], 5); Serial.print(",");
        Serial.print(dRR[2], 5); Serial.print(",");
        Serial.print(dRR[3], 5); Serial.print(",");
        Serial.print(true_x, 1); Serial.print(",");
        Serial.print(true_y, 1); Serial.print(",");
        Serial.print(force_g);  Serial.print(",");
        Serial.println(rep_id);
    }

    // Maintain sample rate
    unsigned long elapsed = millis() - t0;
    if (elapsed < SAMPLE_PERIOD_MS)
        delay(SAMPLE_PERIOD_MS - elapsed);
}
