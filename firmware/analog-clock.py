import time
from datetime import datetime

import RPi.GPIO as GPIO

# Payehaye STEP va DIR baraye 3 motor dar halat BCM (har motor yek aghrabe: sanie, daghigh, sa'at)
SEC_STEP, SEC_DIR = 17, 27
MIN_STEP, MIN_DIR = 18, 19
HOUR_STEP, HOUR_DIR = 20, 21

# Payehaye controli moshtarak beyn-e har 3 driver-e A4988 ta dar paye-haye GPIO sarfe-jooyi shavad
ENABLE_PIN = 22
SLEEP_PIN = 23
RESET_PIN = 24
MS1_PIN, MS2_PIN, MS3_PIN = 5, 6, 13

# Dar motor-e standard-e 1.8 daraje, yek dor-e kamel (360 daraje) = 200 gam-e paye ast
# Ba 1/16 microstep, har gam be 16 micro-gam taghsim mishavad -> 200 * 16 = 3200 pulse dar har dor
BASE_STEPS_PER_REV = 200
MICROSTEP_DIVIDER = 16
STEPS_PER_REV = BASE_STEPS_PER_REV * MICROSTEP_DIVIDER  # 3200

# Zaman-e HIGH budan-e pulse-e STEP va fasele beyn-e 2 pulse (baraye shabih-saz-e Proteus tanzim shode)
PULSE_WIDTH = 0.0005
STEP_INTERVAL = 0.001

# Moghe'iyat-e lahzeyi-e har aghrabe bar hasb-e micro-gam (0 yani noghte-ye 12:00:00)
sec_pos = 0
min_pos = 0
hour_pos = 0

ALL_PINS = [
    SEC_STEP,
    SEC_DIR,
    MIN_STEP,
    MIN_DIR,
    HOUR_STEP,
    HOUR_DIR,
    ENABLE_PIN,
    SLEEP_PIN,
    RESET_PIN,
    MS1_PIN,
    MS2_PIN,
    MS3_PIN,
]

# Estefade az shomare-gozari-e BCM baraye payehaye GPIO-ye Raspberry Pi va khamosh kardan-e warning-ha
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Hame-ye payehaye controli ra be soorat khoruji (OUT) ba meghdar-e avaliye-ye LOW tanzim mikonim
for pin in ALL_PINS:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)


def init_drivers():
    """Driver-haye A4988 ra az halat-e khab kharej, reset va baraye 1/16 microstep fa'al mikonad."""
    # SLEEP dar A4988 active-HIGH ast; ba HIGH shodan, chip az halat-e sleep birun miayad
    GPIO.output(SLEEP_PIN, GPIO.HIGH)

    # RESET active-LOW ast; yek pulse-e kutah-e LOW register-haye dakheli-e driver ra reset mikonad
    GPIO.output(RESET_PIN, GPIO.LOW)
    time.sleep(0.005)
    GPIO.output(RESET_PIN, GPIO.HIGH)
    time.sleep(0.005)

    # Tanzi-e MS1=1, MS2=1, MS3=1 baraye halat-e 1/16 microstep (deghat-e balaye zavie-ye aghrabe)
    GPIO.output(MS1_PIN, GPIO.HIGH)
    GPIO.output(MS2_PIN, GPIO.HIGH)
    GPIO.output(MS3_PIN, GPIO.HIGH)

    # ENABLE dar A4988 active-LOW ast; ba LOW shodan, khoruji-e coil-ha be motor vasl mishavad
    GPIO.output(ENABLE_PIN, GPIO.LOW)
    time.sleep(0.005)


def step_delta(step_pin, dir_pin, current_pos, target_pos):
    """Motor ra be andaze-ye ekhtelaf-e gam ta target_pos (sa'at-gard) harekat midahad."""
    current_pos %= STEPS_PER_REV
    target_pos %= STEPS_PER_REV

    # Mohasebe-ye fasele-ye mosbat ta hadaf dar jahat-e sa'at-gard
    delta = (target_pos - current_pos) % STEPS_PER_REV

    if delta > 0:
        # HIGH baraye jahat-e sa'at-gard (dar soorat-e niaz be pakhs-e jahat mitavan LOW kard)
        GPIO.output(dir_pin, GPIO.HIGH)
        for _ in range(delta):
            # Har labe-ye bala-ravande ya pulse-e HIGH -> LOW roye STEP, motor ra yek gam jolo mibarad
            GPIO.output(step_pin, GPIO.HIGH)
            time.sleep(PULSE_WIDTH)
            GPIO.output(step_pin, GPIO.LOW)
            time.sleep(STEP_INTERVAL)

    return target_pos


def time_to_step_targets(dt):
    """Zaman-e vaghe'i-e dt ra be shomare-ye micro-gam-e hadaf baraye sanie, daghigh va sa'at tabdil mikonad."""
    # Sanie-ye daghigh hamrah ba kasr-e micro-sanie baraye ravani-e bishtar
    sec = dt.second + (dt.microsecond / 1_000_000.0)
    # Har 60 sanie yek dor-e daghigh (360 daraje) -> har sanie 6 daraje baraye sanie-shomar
    minute_exact = dt.minute + (sec / 60.0)
    # Dar sa'at-e 12-ta'i, har 12 sa'at (720 daghigh) yek dor-e kamel -> har sa'at 30 daraje va har daghigh 0.5 daraje
    hour_12_exact = (dt.hour % 12) + (minute_exact / 60.0)

    target_sec = round((sec / 60.0) * STEPS_PER_REV) % STEPS_PER_REV
    target_min = round((minute_exact / 60.0) * STEPS_PER_REV) % STEPS_PER_REV
    target_hour = round((hour_12_exact / 12.0) * STEPS_PER_REV) % STEPS_PER_REV

    return target_sec, target_min, target_hour


def sync_all_motors_to_now():
    """Pas az rowshan shodan, har 3 motor ra az noghte-ye marja' (12:00:00) be sa'at-e vaghe'i mibarad."""
    global sec_pos, min_pos, hour_pos

    now = datetime.now()
    t_sec, t_min, t_hour = time_to_step_targets(now)

    # Har motor az moghe'iyat-e sefr be zavie-ye motenazer ba zaman-e alan miravad ta sar-e jash baystad
    sec_pos = step_delta(SEC_STEP, SEC_DIR, sec_pos, t_sec)
    min_pos = step_delta(MIN_STEP, MIN_DIR, min_pos, t_min)
    hour_pos = step_delta(HOUR_STEP, HOUR_DIR, hour_pos, t_hour)

    print(
        f"Synced to real time {now.strftime('%H:%M:%S')} | "
        f"Steps -> Sec:{sec_pos}, Min:{min_pos}, Hour:{hour_pos}"
    )


def run_clock():
    """Halghe-ye asli-e sa'at: hamgam-sazi-e avaliye va baroz-resani-e sanie-be-sanie ba sa'at-e system."""
    global sec_pos, min_pos, hour_pos

    init_drivers()
    sync_all_motors_to_now()

    last_second = datetime.now().second

    while True:
        now = datetime.now()

        # Faghat vaghti sanie-ye vaghe'i-e system taghir konad, aghrabe-ha be andaze-ye lazem jolo miravand
        if now.second != last_second:
            last_second = now.second
            t_sec, t_min, t_hour = time_to_step_targets(now)

            sec_pos = step_delta(SEC_STEP, SEC_DIR, sec_pos, t_sec)
            min_pos = step_delta(MIN_STEP, MIN_DIR, min_pos, t_min)
            hour_pos = step_delta(HOUR_STEP, HOUR_DIR, hour_pos, t_hour)

            print(
                f"Real Time: {now.strftime('%H:%M:%S')} | "
                f"Sec:{sec_pos} Min:{min_pos} Hour:{hour_pos}"
            )

        # Kootah-tarin entezar baraye jelogiri az masraf-e bi-daleel-e CPU dar halghe-ye polling
        time.sleep(0.05)


try:
    run_clock()
except KeyboardInterrupt:
    # Vaghti karbar ba Ctrl+C barname ra motavaghef konad, be soorat-e tamiz kharej mishavad
    print("Clock stopped by user.")
finally:
    # Gheyre-fa'al kardan-e driver-ha va pak-sazi-e payehaye GPIO ghabl az bastan-e barname
    GPIO.output(ENABLE_PIN, GPIO.HIGH)
    GPIO.output(SLEEP_PIN, GPIO.LOW)
    GPIO.cleanup()
