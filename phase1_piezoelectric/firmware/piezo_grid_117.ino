// ============================================================
// PIEZO 4-SENSOR ARRAY — 117 GRID POINT COLLECTOR
// NIT Jalandhar Minor Project Phase-II 2025-26
// Student : Gagan Sharma (23113024)
// Supervisor: Dr. Aviral Mishra
//
// Hardware:
//   S1 top-left     → GPIO32 (ADC1_CH4)
//   S2 top-right    → GPIO33 (ADC1_CH5)
//   S3 bottom-left  → GPIO34 (ADC1_CH6)
//   S4 bottom-right → GPIO35 (ADC1_CH7)
//
//   Per channel: 10kΩ series + 330kΩ bleed to GND
//   ADC2 NOT used (conflicts with WiFi radio)
//
// Grid: 13 rows × 9 cols = 117 points × 5 taps = 585 events
// Pad : 14cm × 10cm
//
// CSV output format:
//   DATA,s1,s2,s3,s4,n1,n2,n3,n4,x_cm,y_cm,punch_num
// ============================================================

#include <WiFi.h>

#define S1_PIN  32
#define S2_PIN  33
#define S3_PIN  34
#define S4_PIN  35

#define GRID_COLS        9
#define GRID_ROWS        13
#define PAD_W            10.0f
#define PAD_H            14.0f
#define PUNCHES_PER_PT   5

#define HIT_THRESHOLD    80
#define PEAK_WINDOW_MS   80
#define COOLDOWN_MS      500
#define BASELINE_SAMPLES 200

int   pins[4]      = {S1_PIN, S2_PIN, S3_PIN, S4_PIN};
int   baseline[4]  = {0, 0, 0, 0};
float cur_x        = 0.0f;
float cur_y        = 0.0f;
int   punch_count  = 0;
int   total_done   = 0;
bool  running      = false;
float x_step, y_step;
String cmd = "";

void calibrateBaseline() {
    Serial.println("[CAL] Calibrating — do not touch pad...");
    delay(800);
    long acc[4] = {0,0,0,0};
    for (int s = 0; s < BASELINE_SAMPLES; s++) {
        for (int c = 0; c < 4; c++) acc[c] += analogRead(pins[c]);
        delayMicroseconds(500);
    }
    for (int c = 0; c < 4; c++) baseline[c] = (int)(acc[c] / BASELINE_SAMPLES);
    Serial.print("[CAL] Baselines: ");
    for (int c = 0; c < 4; c++) {
        Serial.print("S"); Serial.print(c+1);
        Serial.print("="); Serial.print(baseline[c]);
        if (c < 3) Serial.print("  ");
    }
    Serial.println("\n[CAL] Done.");
}

void parseSerial() {
    while (Serial.available()) {
        char c = (char)Serial.read();
        if (c == '\n' || c == '\r') {
            cmd.trim();
            if (cmd == "START") {
                cur_x = 0.0f; cur_y = 0.0f;
                punch_count = 0; total_done = 0; running = true;
                Serial.println("[START] Collection started.");
                Serial.print("[READY] X="); Serial.print(cur_x,4);
                Serial.print(" Y="); Serial.println(cur_y,4);
            }
            else if (cmd == "STOP")   { running = false; Serial.println("[STOP]"); }
            else if (cmd == "RESUME") { running = true;  Serial.println("[RESUME]"); }
            else if (cmd == "CAL")    { running = false; calibrateBaseline(); }
            else if (cmd == "STATUS") {
                Serial.print("[STATUS] running="); Serial.print(running);
                Serial.print(" X="); Serial.print(cur_x,4);
                Serial.print(" Y="); Serial.print(cur_y,4);
                Serial.print(" punch="); Serial.print(punch_count);
                Serial.print("/"); Serial.print(PUNCHES_PER_PT);
                Serial.print(" total="); Serial.println(total_done);
            }
            cmd = "";
        } else { cmd += c; }
    }
}

void advanceGrid() {
    punch_count = 0;
    cur_x += x_step;
    if (cur_x > PAD_W + 0.01f) { cur_x = 0.0f; cur_y += y_step; }
    if (cur_y > PAD_H + 0.01f) {
        Serial.println("[COMPLETE] All 117 grid points done. 585 events collected.");
        running = false; return;
    }
    Serial.print("[NEXT] X="); Serial.print(cur_x,4);
    Serial.print(" Y="); Serial.println(cur_y,4);
}

void setup() {
    Serial.begin(115200);
    WiFi.mode(WIFI_OFF); btStop(); delay(200);
    x_step = PAD_W / (float)(GRID_COLS - 1);
    y_step = PAD_H / (float)(GRID_ROWS - 1);
    Serial.println();
    Serial.println("============================================");
    Serial.println(" PIEZO 4-SENSOR — 117 GRID POINT COLLECTOR");
    Serial.println(" NIT Jalandhar | Gagan Sharma | 23113024");
    Serial.println("============================================");
    Serial.println(" Pins: S1=GPIO32  S2=GPIO33");
    Serial.println("       S3=GPIO34  S4=GPIO35");
    Serial.println(" Grid: 13 rows x 9 cols = 117 points");
    Serial.println(" Taps : 5 per point = 585 total");
    Serial.println(" Commands: START | STOP | RESUME | CAL | STATUS");
    Serial.println(" CSV: DATA,s1,s2,s3,s4,n1,n2,n3,n4,x_cm,y_cm,punch_num");
    Serial.println("============================================");
    calibrateBaseline();
    Serial.println("[WAIT] Send START from Jupyter when ready.");
}

void loop() {
    parseSerial();
    if (!running) return;
    int raw[4];
    for (int c = 0; c < 4; c++) raw[c] = analogRead(pins[c]);
    bool triggered = false;
    for (int c = 0; c < 4; c++)
        if (abs(raw[c] - baseline[c]) > HIT_THRESHOLD) { triggered = true; break; }
    if (!triggered) { delayMicroseconds(300); return; }
    int peak[4] = {0,0,0,0};
    unsigned long t0 = millis();
    while (millis() - t0 < PEAK_WINDOW_MS) {
        for (int c = 0; c < 4; c++) {
            int v = abs(analogRead(pins[c]) - baseline[c]);
            if (v > peak[c]) peak[c] = v;
        }
        delayMicroseconds(200);
    }
    int max_peak = 0;
    for (int c = 0; c < 4; c++) if (peak[c] > max_peak) max_peak = peak[c];
    if (max_peak < HIT_THRESHOLD) { delay(COOLDOWN_MS); return; }
    float norm[4];
    for (int c = 0; c < 4; c++) norm[c] = (float)peak[c] / (float)(max_peak + 1);
    punch_count++; total_done++;
    Serial.print("DATA,");
    for (int c = 0; c < 4; c++) { Serial.print(peak[c]); Serial.print(","); }
    for (int c = 0; c < 4; c++) { Serial.print(norm[c],5); Serial.print(","); }
    Serial.print(cur_x,4); Serial.print(",");
    Serial.print(cur_y,4); Serial.print(",");
    Serial.println(punch_count);
    Serial.print("[PT] ("); Serial.print(cur_x,2);
    Serial.print(","); Serial.print(cur_y,2);
    Serial.print(") punch="); Serial.print(punch_count);
    Serial.print("/5  total="); Serial.println(total_done);
    if (punch_count >= PUNCHES_PER_PT) advanceGrid();
    delay(COOLDOWN_MS);
}
