// Electronics case for the Super 8 scanner: driver PCB, Raspberry Pi 4, fuse holder, rocker switch.
// Original design. Units: mm. Open in OpenSCAD (brew install openscad).
//
//   part = "base" | "lid" | "both" (side by side, for printing) | "assembly" (lid lifted) | "mockup" (see-through case, lid off, with models of every part)
//
// Layout, seen from above (front wall at the bottom):
//
//   +--------------------------------------------------+
//   | bay |   driver PCB 81 x 68.5   |  Raspberry Pi 4  |  back wall: Pi USB + Ethernet, Pico USB cable
//   |fuse |  (jack faces the front)  |  (rotated 90)    |  right wall: Pi USB-C power, micro HDMI x2
//   |switch|                          |                  |  left wall: fuse holder, switch, motor cables
//   +--------------------------------------------------+
//   front wall: 24 V barrel jack on the PCB, microSD slot of the Pi
//
// Everything marked VERIFY is a guess from typical parts. or measure the parts you actually bought, and change the numbers below.

$fn = 48;
part = "both";

// ---- shell ----
wall = 3;
floor_t = 3;
lid_t = 3;
standoff = 6;       // height of the PCB and Pi above the floor
clear_above = 26;   // free height above the PCB top: driver on an 8.5 mm socket with heatsink is about 20, Pico about 12

// ---- driver PCB (KiCad coordinates: x right, y DOWN, origin top-left of the board) ----
pcb_w = 81;  pcb_h = 68.5;  pcb_t = 1.6;
pcb_holes = [[3.5, 3.5], [77.5, 3.5], [3.5, 65], [77.5, 65]];   // 3.2 mm holes
jack_cx = 12.5;                  // J1 barrel jack axis (x of its pad 1); body 9 wide x 11 tall x 13.5 long, barrel hole centre 6.2 above the board
jack_axis_z = 6.2;
d1_led = [54.6, 65.35];          // 24 V LED
d2_led = [20.35, 5.05];          // 3V3 LED
motor_y = [[9.6, 20.8], [35.0, 46.2]];   // J2, J3 motor headers (KiCad y), near the left edge
pico_usb_x = 62.23;              // centre of the Pico, its USB faces the back wall
driver_boxes = [[24.3, 41.7, 5.3, 25.2], [24.3, 41.7, 30.7, 50.6]];   // x0 x1 y0 y1 of U2 and U3

// ---- Raspberry Pi 4 (u along the 85 mm edge, v measured from the port edge) ----
pi_l = 85;  pi_s = 56;  pi_t = 1.4;
pi_holes = [[3.5, 3.5], [61.5, 3.5], [3.5, 52.5], [61.5, 52.5]];   // 58 x 49 pattern, M2.5
pi_csi = [46, 11.4];             // CSI connector centre (u, v) from the official Pi 4 drawing: audio jack 53.5 minus 7.5 = 46; it is 22 mm long across v, Z=5.5

// ---- panel parts ----
fuse_hole = 12;                  // Joinfworld holder: thread 11.4 mm (0.45"), head 14.7 mm (0.58"), body 32.5 mm long, wires 147 mm
fuse_y = 14;  fuse_z = 12;       // centre on the left wall (y from the front, z above the floor)
sw_w = 13.2;  sw_h = 19.2;       // rocker switch mounting hole 19.2 x 13.2 (from the listing); flange 21 x 15; 13.2 deep + 8.2 pins
sw_panel = 1.5;                  // snap-in switches need a 1-2 mm panel: the wall is thinned to this around the switch
sw_y = 76;    sw_z = 16;
motor_slot_z = [8, 22];          // Dupont cables leave through the left wall here

// ---- layout ----
bay = 36;  gap_l = 4;  gap_mid = 8;  gap_r = 2;
gap_front_pcb = 0.5;   // small, so the plug barrel reaches the jack through the wall
gap_front_pi = 2;
pcb_x0 = bay + gap_l;
pcb_y0 = gap_front_pcb;
pi_x_right = pcb_x0 + pcb_w + gap_mid + pi_s;   // Pi right edge (its port edge)
pi_y0 = gap_front_pi;
in_x = pi_x_right + gap_r;
in_y = max(pi_y0 + pi_l, pcb_y0 + pcb_h) + 2;
in_z = standoff + pcb_t + clear_above;
pcb_top = standoff + pcb_t;
pi_top = standoff + pi_t;

function pc(kx, ky) = [pcb_x0 + kx, pcb_y0 + pcb_h - ky];      // KiCad point to case plan view
function pp(u, v) = [pi_x_right - v, pi_y0 + u];               // Pi point to case plan view
boss_d = 6.6;   // lid screw bosses: a half circle on the inside, straight sides into the front and back walls
posts = [[bay - 3, boss_d / 2], [pcb_x0 + pcb_w + gap_mid / 2, boss_d / 2],
         [bay - 3, in_y - boss_d / 2], [pcb_x0 + pcb_w + gap_mid / 2, in_y - boss_d / 2]];

module box(x0, y0, z0, x1, y1, z1) {
    translate([min(x0, x1), min(y0, y1), min(z0, z1)]) cube([abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)]);
}

module post(p, od, id, h) {
    translate([p[0], p[1], 0]) difference() {
        cylinder(d = od, h = h);
        translate([0, 0, 1]) cylinder(d = id, h = h);
    }
}

module base() {
    difference() {
        translate([-wall, -wall, -floor_t]) cube([in_x + 2 * wall, in_y + 2 * wall, floor_t + in_z]);
        box(0, 0, 0, in_x, in_y, in_z + 1);

        // front wall: PCB barrel jack and the Pi microSD slot
        jx = pcb_x0 + jack_cx;
        box(jx - 6.5, -wall - 1, pcb_top + jack_axis_z - 6.5, jx + 6.5, 1, pcb_top + jack_axis_z + 6.5);
        box(jx - 8, -wall - 1, pcb_top + jack_axis_z - 8, jx + 8, -wall + 1.5, pcb_top + jack_axis_z + 8);   // recess: plug barrel needs the wall thin
        sdx = pi_x_right - pi_s / 2;
        box(sdx - 8, -wall - 1, standoff - 4, sdx + 8, 1, standoff);

        // left wall: fuse holder, rocker switch, motor cables
        translate([-wall - 1, fuse_y, fuse_z]) rotate([0, 90, 0]) cylinder(d = fuse_hole, h = wall + 2);
        box(-wall - 1, sw_y - sw_w / 2, sw_z - sw_h / 2, 1, sw_y + sw_w / 2, sw_z + sw_h / 2);
        box(-wall + sw_panel, sw_y - 12, sw_z - 12, 1, sw_y + 12, sw_z + 12);   // thin the wall for the snap-in clips
        y_a = pc(0, motor_y[0][1])[1] - 2;                    // front-most header edge
        y_b = pc(0, motor_y[1][0])[1] + 2;
        box(-wall - 1, min(y_a, pc(0, motor_y[1][1])[1] - 2), motor_slot_z[0],
            1, max(pc(0, motor_y[0][0])[1] + 2, y_b), motor_slot_z[1]);

        // right wall: Pi USB-C power, micro HDMI x2, audio
        box(in_x - 1, pi_y0 + 4, pi_top - 0.5, in_x + wall + 1, pi_y0 + 61, pi_top + 7);   // USB-C 3.2, HDMI 3.0, audio 6.0 high

        // back wall: Pi USB x2 and Ethernet; slot for the Pico USB cable
        box(pi_x_right - 54.5, in_y - 1, pi_top - 0.5, pi_x_right - 1.5, in_y + wall + 1, pi_top + 17);
        px = pcb_x0 + pico_usb_x;
        box(px - 5, in_y - 1, pcb_top + 7, px + 5, in_y + wall + 1, pcb_top + 17);
    }
    // standoffs: M3 self-tapping for the PCB, M2.5 for the Pi, M3 for the lid
    for (h = pcb_holes) post(pc(h[0], h[1]), 7, 2.6, standoff);
    for (h = pi_holes) post(pp(h[0], h[1]), 6, 2.1, standoff);
    for (p = posts) difference() {   // wall boss: semicircle plus a rectangle that runs into the wall
        union() {
            translate([p[0], p[1], 0]) cylinder(d = boss_d, h = in_z);
            translate([p[0] - boss_d / 2, p[1] < in_y / 2 ? -0.5 : p[1], 0])
                cube([boss_d, (p[1] < in_y / 2 ? p[1] + 0.5 : in_y - p[1] + 0.5), in_z]);
        }
        translate([p[0], p[1], 1]) cylinder(d = 2.6, h = in_z);
    }
}

module lid() {
    difference() {
        translate([-wall, -wall, 0]) cube([in_x + 2 * wall, in_y + 2 * wall, lid_t]);
        // screws, countersunk
        for (p = posts) translate([p[0], p[1], -0.1]) {
            cylinder(d = 3.4, h = lid_t + 1);
            translate([0, 0, lid_t - 1.6]) cylinder(d1 = 3.4, d2 = 6.4, h = 1.7);
        }
        // vents over the two driver modules
        for (b = driver_boxes) for (i = [0 : 5]) {
            c = pc(b[0] + 2 + i * 3, b[2]);
            c2 = pc(b[0] + 2 + i * 3, b[3]);
            box(c[0] - 0.6, c2[1] + 2, -1, c[0] + 0.6, c[1] - 2, lid_t + 1);
        }
        // LED holes (use a short piece of clear 1.75 mm filament as a light pipe, or bend the LED over)
        for (l = [d1_led, d2_led]) translate([pc(l[0], l[1])[0], pc(l[0], l[1])[1], -1]) cylinder(d = 3.4, h = lid_t + 2);
        // camera ribbon
        c = pp(pi_csi[0], pi_csi[1]);
        box(c[0] - 10, c[1] - 4, -1, c[0] + 10, c[1] + 4, lid_t + 1);   // 20 along v (ribbon is 16 wide), 8 along u
        // engraved labels
        translate([pc(d1_led[0], d1_led[1])[0] - 6, pc(d1_led[0], d1_led[1])[1] + 5, lid_t - 0.6])
            linear_extrude(1) text("24V", size = 4);
        translate([pc(d2_led[0], d2_led[1])[0] - 6, pc(d2_led[0], d2_led[1])[1] - 8, lid_t - 0.6])
            linear_extrude(1) text("3V3", size = 4);
    }
}

// models of the real parts, for the mockup and the fit check (not printed)
module kbox(x0, x1, y0, y1, z0, h, col, a = 1) {   // box from KiCad coordinates
    c0 = pc(x0, y0); c1 = pc(x1, y1);
    color(col, a) translate([min(c0[0], c1[0]), min(c0[1], c1[1]), z0]) cube([abs(c1[0] - c0[0]), abs(c1[1] - c0[1]), h]);
}
module ghosts() {
    color("seagreen") translate([pcb_x0, pcb_y0, standoff]) cube([pcb_w, pcb_h, pcb_t]);
    // drivers: sockets, module, heatsink
    for (b = driver_boxes) {
        kbox(b[0] + 1.1, b[0] + 2.4, b[2], b[3], pcb_top, 8.5, "black");
        kbox(b[1] - 2.4, b[1] - 1.1, b[2], b[3], pcb_top, 8.5, "black");
        kbox(b[0] + 1.1, b[1] - 1.1, b[2], b[3], pcb_top + 8.5, 1.6, "royalblue");
        kbox(b[0] + 4, b[1] - 4, b[2] + 5, b[3] - 5, pcb_top + 10.1, 9, "silver");
    }
    // Pico on sockets; USB faces the back wall
    kbox(53.3 - 1.3, 53.3 + 1.3, 5, 56, pcb_top, 8.5, "black");
    kbox(71.1 - 1.3, 71.1 + 1.3, 5, 56, pcb_top, 8.5, "black");
    kbox(51.7, 72.7, 5, 56, pcb_top + 8.5, 1, "darkred");
    kbox(58.2, 66.2, 3.8, 9.5, pcb_top + 9.5, 2.8, "silver");
    // 24 V jack, screw terminals, switch terminal, caps, LEDs
    kbox(jack_cx - 4.5, jack_cx + 4.5, 54.8, 68.3, pcb_top, 11, "dimgray");
    kbox(19.8, 31.0, 56.5, 67.6, pcb_top, 10, "royalblue");
    kbox(32.5, 43.7, 56.5, 67.6, pcb_top, 10, "royalblue");
    kbox(45.0, 51.6, 58.6, 66.5, pcb_top, 8, "royalblue");
    for (c = [[17.8, 27.0], [19.0, 48.9]]) { q = pc(c[0], c[1]); color("black") translate([q[0], q[1], pcb_top]) cylinder(d = 8, h = 11.5); }
    for (l = [[d1_led, "red"], [d2_led, "limegreen"]]) { q = pc(l[0][0], l[0][1]); color(l[1]) translate([q[0], q[1], pcb_top]) cylinder(d = 3, h = 8); }
    // motor plugs and cables to the left wall slot
    for (m = motor_y) {
        kbox(7.0, 10.8, m[0], m[1], pcb_top, 10.5, "white");
        c0 = pc(0, m[0]); c1 = pc(0, m[1]);
        color("crimson") translate([-wall, (c0[1] + c1[1]) / 2 - 3, pcb_top + 9]) cube([pcb_x0 + 8 + wall, 6, 5]);
    }
    // Raspberry Pi 4 (rotated): board, connectors, camera ribbon
    color("darkgreen") translate([pi_x_right - pi_s, pi_y0, standoff]) cube([pi_s, pi_l, pi_t]);
    module pib(u0, u1, v0, v1, h, col) {
        a = pp(u0, v0); b = pp(u1, v1);
        color(col) translate([min(a[0], b[0]), min(a[1], b[1]), pi_top]) cube([abs(b[0] - a[0]), abs(b[1] - a[1]), h]);
    }
    pib(66, 85, 1.5, 17, 16, "silver");        // USB stack, v = 9
    pib(66, 85, 19.5, 34.5, 16, "silver");     // USB stack, v = 27
    pib(64, 85, 37.8, 53.8, 13.5, "gainsboro"); // Ethernet
    pib(6.6, 15.8, 0, 8, 3.2, "silver");       // USB-C
    pib(22.4, 29.6, 0, 6.5, 3, "silver");      // micro HDMI 0
    pib(35.9, 43.1, 0, 6.5, 3, "silver");      // micro HDMI 1
    pib(47.5, 59.5, 0, 14, 6, "black");        // audio jack
    pib(43.5, 48.5, 0, 22.5, 5.5, "gray");     // camera connector
    pib(3.5, 54.5, 52, 56, 8.5, "black");      // GPIO header
    rb = pp(pi_csi[0], pi_csi[1]);
    color("orange") translate([rb[0] - 8, rb[1] - 0.15, pi_top]) cube([16, 0.3, in_z + 25 - pi_top]);
    // Pico USB cable out of the back wall and into a Pi USB port
    px = pcb_x0 + pico_usb_x; py = pc(0, 3.8)[1]; cz = pcb_top + 11;
    ux = pi_x_right - 9;
    color("dimgray") {
        translate([px - 1.5, py, cz - 1.5]) cube([3, in_y + wall + 9 - py, 3]);
        translate([px - 1.5, in_y + wall + 6, cz - 1.5]) cube([ux - px + 3, 3, 3]);
        translate([ux - 1.5, in_y - 1, cz - 1.5]) cube([3, wall + 10, 3]);
    }
    // fuse holder and switch on the left wall
    color("orange") translate([-wall, fuse_y, fuse_z]) rotate([0, 90, 0]) cylinder(d = 11.4, h = 32.5 - 8 + wall);
    color("orange") translate([-wall - 8, fuse_y, fuse_z]) rotate([0, 90, 0]) cylinder(d = 14.7, h = 8);
    color("red") translate([-wall - 4, sw_y - sw_w / 2, sw_z - sw_h / 2]) cube([4 + wall + 13.2, sw_w, sw_h]);
}

module solid_base() { color([0.75, 0.75, 0.78, 0.35]) base(); }

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "assembly") { solid_base(); ghosts(); translate([0, 0, in_z + 12]) lid(); }
else if (part == "mockup") { solid_base(); ghosts(); }
else { base(); translate([0, in_y + 3 * wall + 10, -floor_t]) lid(); }

echo(str("inside ", in_x, " x ", in_y, " x ", in_z, " mm; outside ", in_x + 2 * wall, " x ", in_y + 2 * wall, " x ", in_z + floor_t, " mm"));
