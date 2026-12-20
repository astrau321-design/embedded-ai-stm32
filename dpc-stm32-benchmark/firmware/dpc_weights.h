#pragma once
/* Exported from sim/dpc_weights.npz (W1 shape 1x16, b1 16, W2 16x1, b2 1).
   Fixed 17 Dec 2026: the previous header declared DPC_W1[1] while
   dpc_inference.c reads DPC_W1[0..15] — an out-of-bounds read on target. */
static const float DPC_W1[16] = {0.195334f, 0.351830f, -0.036871f, -1.300329f, -0.377177f, -1.018361f, 0.239694f, 1.571996f, -0.496658f, -0.611087f, 1.167798f, 0.409854f, 0.116350f, -0.869229f, 0.192316f, 0.676680f};
static const float DPC_B1[16] = {0.026002f, -0.010669f, 0.029666f, -0.224170f, -0.080483f, -0.037709f, 0.014773f, 0.106452f, 0.023311f, -0.010849f, -0.642263f, -0.030151f, 0.006234f, 0.101924f, 0.029809f, -0.146939f};
static const float DPC_W2[16] = {-0.699456f, -0.312174f, -0.905215f, -0.772558f, -0.828645f, -0.135588f, -0.674882f, 0.499768f, 0.185936f, 0.010253f, -1.508848f, -0.363509f, -0.056117f, 0.129611f, -0.787522f, -0.365518f};
static const float DPC_B2 = -0.059233f;
