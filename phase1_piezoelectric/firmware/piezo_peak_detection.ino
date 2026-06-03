// ============================================================
// PHASE 1 — PIEZOELECTRIC 4-SENSOR ARRAY
// Peak detection on 14cm × 10cm pad
//
// Pin mapping:
//   S1 top-left     → GPIO32 (ADC1_CH4)
//   S2 top-right    → GPIO33 (ADC1_CH5)
//   S3 bottom-left  → GPIO34 (ADC1_CH6)
//   S4 bottom-right → GPIO35 (ADC1_CH7)
//
// Grid positions (cm):
//   P1 (2.5, 3.5)   P2 (7.5, 3.5)
//   P3 (2.5,10.5)   P4 (7.5,10.5)
//
// Protocol to Jupyter:
//   EVENT,s1_peak,s2_peak,s3_peak,s4_peak,x_cm,y_cm,punch_id
//
// Commands from Jupyter:
//   SET_POS X Y    → set current true position
//   RESET          → reset punch counter
// ============================================================

// ── PINS ────────────────────────────────────────────────────
#define S1_PIN  32
#define S2_PIN  33
#define S3_PIN  34
#define S4_PIN  35

// ── CONFIG ──────────────────────────────────────────────────
#define SAMPLE_RATE_US    500     // sample every 500µs = 2kHz
#define HIT_THRESHOLD     150    // ADC counts above baseline to trigger
#define PEAK_WINDOW_MS    80     // capture window after trigger (ms)
#define COOLDOWN_MS       400    // minimum gap between punches (ms)
#define BASELINE_SAMPLES  300    // samples to compute resting baseline

// ── STATE ────────────────────────────────────────────────────
int  baseline[4]   = {0, 0, 0, 0};
int  pins[4]       = {S1_PIN, S2_PIN, S3_PIN, S4_PIN};
float true_x       = 2.5;   // default: P1
float true_y       = 3.5;
int  punch_id      = 0;
bool waiting       = true;  // waiting for SET_POS command

// ── COMMAND BUFFER ───────────────────────────────────────────
String cmd_buf = "";

// ── CALIBRATE BASELINE ──────────────────────────────────────
void calibrateBaseline()
{
    Serial.println("[CAL] Calibrating baseline — do not touch pad...");
    delay(500);

    long acc[4] = {0,0,0,0};
    for (int s = 0; s < BASELINE_SAMPLES; s++) {
        for (int c = 0; c < 4; c++)
            acc[c] += analogRead(pins[c]);
        delayMicroseconds(500);
    }
    for (int c = 0; c < 4; c++) {
        baseline[c] = (int)(acc[c] / BASELINE_SAMPLES);
    }

    Serial.print("[CAL] Baselines: ");
    for (int c = 0; c < 4; c++) {
        Serial.print("S"); Serial.print(c+1);
        Serial.print("="); Serial.print(baseline[c]);
        if (c < 3) Serial.print("  ");
    }
    Serial.println();
    Serial.println("[CAL] Done. Send SET_POS X Y to begin.");
}

// ── PARSE SERIAL COMMANDS ────────────────────────────────────
void parseCommands()
{
    while (Serial.available())
    {
        char c = (char)Serial.read();
        if (c == '\n' || c == '\r')
        {
            cmd_buf.trim();
            if (cmd_buf.length() == 0) { cmd_buf = ""; return; }

            if (cmd_buf.startsWith("SET_POS"))
            {
                // Format: SET_POS 2.5 3.5
                int sp1 = cmd_buf.indexOf(' ');
                int sp2 = cmd_buf.indexOf(' ', sp1+1);
                if (sp1 > 0 && sp2 > sp1) {
                    true_x = cmd_buf.substring(sp1+1, sp2).toFloat();
                    true_y = cmd_buf.substring(sp2+1).toFloat();
                    punch_id = 0;
                    waiting = false;
                    Serial.print("[POS] Set to X="); Serial.print(true_x);
                    Serial.print(" Y="); Serial.print(true_y);
                    Serial.println(" — punch away!");
                } else {
                    Serial.println("[ERR] Format: SET_POS X Y");
                }
            }
            else if (cmd_buf == "RESET")
            {
                punch_id = 0;
                waiting = true;
                Serial.println("[RESET] Punch counter reset. Send SET_POS X Y.");
            }
            else if (cmd_buf == "CAL")
            {
                waiting = true;
                calibrateBaseline();
            }
            else if (cmd_buf == "STATUS")
            {
                Serial.print("[STATUS] X="); Serial.print(true_x);
                Serial.print(" Y="); Serial.print(true_y);
                Serial.print(" punches="); Serial.println(punch_id);
            }
            else
            {
                Serial.println("[ERR] Unknown: " + cmd_buf);
            }
            cmd_buf = "";
        }
        else { cmd_buf += c; }
    }
}

// ── SETUP ────────────────────────────────────────────────────
void setup()
{
    Serial.begin(115200);

    // Disable WiFi/BT for clean ADC1
    WiFi.mode(WIFI_OFF);
    btStop();
    delay(100);

    Serial.println();
    Serial.println("===========================================");
    Serial.println(" PIEZO 4-SENSOR ARRAY — DATA COLLECTION");
    Serial.println("===========================================");
    Serial.println("Commands:");
    Serial.println("  SET_POS X Y   e.g. SET_POS 2.5 3.5");
    Serial.println("  RESET         reset punch counter");
    Serial.println("  CAL           recalibrate baseline");
    Serial.println("  STATUS        show current state");
    Serial.println();
    Serial.println("Grid positions:");
    Serial.println("  P1: SET_POS 2.5 3.5   (top-left quadrant)");
    Serial.println("  P2: SET_POS 7.5 3.5   (top-right quadrant)");
    Serial.println("  P3: SET_POS 2.5 10.5  (bottom-left quadrant)");
    Serial.println("  P4: SET_POS 7.5 10.5  (bottom-right quadrant)");
    Serial.println();

    // Print CSV header
    Serial.println("EVENT,s1_peak,s2_peak,s3_peak,s4_peak,s1_norm,s2_norm,s3_norm,s4_norm,x_cm,y_cm,punch_id");

    calibrateBaseline();
}

// ── MAIN LOOP ────────────────────────────────────────────────
void loop()
{
    parseCommands();

    if (waiting) return;

    // Read all 4 channels
    int raw[4];
    for (int c = 0; c < 4; c++)
        raw[c] = analogRead(pins[c]);

    // Check if any channel exceeds threshold
    bool triggered = false;
    for (int c = 0; c < 4; c++) {
        if (abs(raw[c] - baseline[c]) > HIT_THRESHOLD) {
            triggered = true;
            break;
        }
    }

    if (!triggered) {
        delayMicroseconds(SAMPLE_RATE_US);
        return;
    }

    // ── PEAK CAPTURE WINDOW ─────────────────────────────────
    int peak[4] = {0,0,0,0};
    unsigned long window_start = millis();

    while (millis() - window_start < PEAK_WINDOW_MS)
    {
        for (int c = 0; c < 4; c++) {
            int v = abs(analogRead(pins[c]) - baseline[c]);
            if (v > peak[c]) peak[c] = v;
        }
        delayMicroseconds(500);
    }

    // Require at least one channel above threshold (filter noise)
    int max_peak = 0;
    for (int c = 0; c < 4; c++)
        if (peak[c] > max_peak) max_peak = peak[c];

    if (max_peak < HIT_THRESHOLD) {
        delay(COOLDOWN_MS);
        return;
    }

    // ── LOG EVENT ────────────────────────────────────────────
    punch_id++;

    // Normalize: divide each channel by the max peak so
    // the dominant sensor = 1.0 and others are fractions.
    // This makes the ML model geometry-independent.
    float norm[4];
    for (int c = 0; c < 4; c++)
        norm[c] = (float)peak[c] / (float)(max_peak + 1);

    Serial.print("EVENT,");
    Serial.print(peak[0]); Serial.print(",");
    Serial.print(peak[1]); Serial.print(",");
    Serial.print(peak[2]); Serial.print(",");
    Serial.print(peak[3]); Serial.print(",");
    Serial.print(norm[0], 4); Serial.print(",");
    Serial.print(norm[1], 4); Serial.print(",");
    Serial.print(norm[2], 4); Serial.print(",");
    Serial.print(norm[3], 4); Serial.print(",");
    Serial.print(true_x, 1); Serial.print(",");
    Serial.print(true_y, 1); Serial.print(",");
    Serial.println(punch_id);

    // Progress feedback
    Serial.print("[INFO] Punch ");
    Serial.print(punch_id);
    Serial.print("/10 at (");
    Serial.print(true_x); Serial.print(",");
    Serial.print(true_y); Serial.println(")");

    if (punch_id >= 10) {
        Serial.println("[DONE] 10 punches complete. Send SET_POS for next position.");
        waiting = true;
    }

    // Cooldown — prevents double-counting a single punch
    delay(COOLDOWN_MS);
}
