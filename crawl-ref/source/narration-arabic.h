/**
 * @file
 * @brief Editable, aligned Jordanian Arabic narration rendering.
 */

#pragma once

#include <string>

#include "mpr.h"

// If Arabic narration is enabled and the channel is gameplay narration,
// replace an English message with Arabic, romanization, and English lines.
// Returns true when output contains a replacement (including a clearly marked
// three-line placeholder for untranslated gameplay narration).
bool render_arabic_narration(const std::string &message,
                             msg_channel_type channel,
                             std::string &output);

// Log every eligible message to a per-session audit file, cleared on app start.
void log_arabic_narration(const std::string &message,
                          msg_channel_type channel);
