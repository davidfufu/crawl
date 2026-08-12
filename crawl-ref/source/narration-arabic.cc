/**
 * @file
 * @brief Editable, aligned Jordanian Arabic narration rendering.
 */

#include "AppHdr.h"

#include "narration-arabic.h"

#include <fstream>
#include <iterator>
#include <regex>
#include <unordered_map>
#include <unordered_set>

#include "files.h"
#include "format.h"
#include "initfile.h"
#include "json.h"
#include "options.h"
#include "state.h"
#include "stringutil.h"
#include "unicode.h"

namespace
{
struct narration_segment
{
    int group;
    int word;
    string text;
    string separator;
};

struct narration_entry
{
    string id;
    vector<narration_segment> english;
    vector<narration_segment> arabic;
    vector<narration_segment> romanization;
    regex pattern;
    bool flat = false;
};

struct narration_term
{
    string arabic;
    string romanization;
};

struct arabic_form
{
    char32_t isolated;
    char32_t final;
    char32_t initial;
    char32_t medial;
};

struct glyph_cluster
{
    char32_t base;
    vector<char32_t> marks;
};

static const char * const unit_colours[] =
{
    "lightred", "lightblue", "lightgreen", "yellow",
    "lightmagenta", "lightcyan", "white",
};

// Crawl's formatted strings do not expose an underline operation in both
// console and local Tiles. Dark backgrounds are the portable phrase-level
// channel; foreground tints remain the finer word-correspondence channel.

static unordered_map<string, narration_entry> entries;
static unordered_map<string, vector<narration_entry>> pattern_entries;
static unordered_map<string, narration_term> terms;
static unordered_set<string> logged_missing;
static bool load_attempted = false;
static string loaded_catalog;
static bool session_file_truncated = false;

static bool _eligible_channel(msg_channel_type channel)
{
    switch (channel)
    {
    // These are interface, inspection, or developer messages rather than the
    // progressing gameplay narration requested by this mode.
    case MSGCH_PROMPT:
    case MSGCH_EXAMINE_FILTER:
    case MSGCH_DIAGNOSTICS:
    case MSGCH_ERROR:
    case MSGCH_DGL_MESSAGE:
        return false;
    default:
        return true;
    }
}

static string _normalise_english(const string &tagged)
{
    const string plain = formatted_string::parse_string(tagged).tostring();
    string result;
    bool pending_space = false;
    for (char c : plain)
    {
        if (c == ' ' || c == '\t' || c == '\r' || c == '\n')
        {
            pending_space = !result.empty();
            continue;
        }
        if (pending_space)
            result += ' ';
        result += c;
        pending_space = false;
    }
    return result;
}

static string _lookup_key(const string &english)
{
    const size_t space = english.find(' ');
    return english.substr(0, space);
}

static JsonNode *_member(JsonNode *object, const char *key, JsonTag tag)
{
    JsonNode *node = json_find_member(object, key);
    return node && node->tag == tag ? node : nullptr;
}

static bool _load_column(JsonNode *columns, const char *name,
                         vector<narration_segment> &segments)
{
    JsonNode *array = _member(columns, name, JSON_ARRAY);
    if (!array)
        return false;
    JsonNode *node;
    json_foreach(node, array)
    {
        if (node->tag != JSON_OBJECT)
            return false;
        JsonNode *group = _member(node, "g", JSON_NUMBER);
        JsonNode *word = _member(node, "w", JSON_NUMBER);
        JsonNode *text = _member(node, "t", JSON_STRING);
        JsonNode *separator = _member(node, "sp", JSON_STRING);
        if (!group || !word || !text || !separator)
            return false;
        segments.push_back({ static_cast<int>(group->number_),
                             static_cast<int>(word->number_), text->string_,
                             separator->string_ });
    }
    return !segments.empty();
}

static bool _load_catalog()
{
    const string requested = Options.arabic_narration_file;
    if (load_attempted && requested == loaded_catalog)
        return !entries.empty() || !pattern_entries.empty();

    load_attempted = true;
    loaded_catalog = requested;
    entries.clear();
    pattern_entries.clear();
    terms.clear();

    const string path = datafile_path(requested, false, true);
    if (path.empty())
    {
        fprintf(stderr, "Arabic narration catalog not found: %s\n",
                requested.c_str());
        return false;
    }

    ifstream input(path.c_str(), ios::in | ios::binary);
    if (!input)
        return false;
    const string document((istreambuf_iterator<char>(input)),
                          istreambuf_iterator<char>());
    JsonNode *root = json_decode(document.c_str());
    if (!root || root->tag != JSON_OBJECT)
    {
        fprintf(stderr, "Invalid Arabic narration JSON: %s\n", path.c_str());
        if (root)
            json_delete(root);
        return false;
    }

    JsonNode *term_array = _member(root, "terms", JSON_ARRAY);
    if (term_array)
    {
        JsonNode *term_node;
        json_foreach(term_node, term_array)
        {
            if (term_node->tag != JSON_OBJECT)
                continue;
            JsonNode *english = _member(term_node, "english", JSON_STRING);
            JsonNode *arabic = _member(term_node, "arabic", JSON_STRING);
            JsonNode *romanization =
                _member(term_node, "romanization", JSON_STRING);
            if (english && arabic && romanization)
            {
                terms[_normalise_english(english->string_)] =
                    { arabic->string_, romanization->string_ };
            }
        }
    }

    JsonNode *entry_array = _member(root, "entries", JSON_ARRAY);
    if (!entry_array)
    {
        fprintf(stderr, "Arabic narration catalog has no entries array: %s\n",
                path.c_str());
        json_delete(root);
        return false;
    }

    JsonNode *entry_node;
    json_foreach(entry_node, entry_array)
    {
        if (entry_node->tag != JSON_OBJECT)
            continue;
        JsonNode *id = _member(entry_node, "id", JSON_STRING);
        JsonNode *english = _member(entry_node, "english", JSON_STRING);
        JsonNode *english_pattern =
            _member(entry_node, "english_pattern", JSON_STRING);
        JsonNode *key = _member(entry_node, "key", JSON_STRING);
        JsonNode *columns = _member(entry_node, "columns", JSON_OBJECT);
        if (!id || (!english && !english_pattern) || !columns)
            continue;

        narration_entry entry;
        entry.id = id->string_;
        JsonNode *flat_node = _member(entry_node, "flat", JSON_BOOL);
        if (flat_node && flat_node->bool_)
            entry.flat = true;
        if (!_load_column(columns, "english", entry.english)
            || !_load_column(columns, "arabic", entry.arabic)
            || !_load_column(columns, "romanization", entry.romanization))
        {
            continue;
        }
        if (english)
            entries[_normalise_english(english->string_)] = entry;
        else
        {
            try
            {
                entry.pattern = regex(english_pattern->string_);
                pattern_entries[key ? key->string_ : ""].push_back(entry);
            }
            catch (const regex_error &)
            {
                fprintf(stderr, "Invalid Arabic narration pattern %s\n",
                        id->string_);
            }
        }
    }

    json_delete(root);
    return !entries.empty() || !pattern_entries.empty();
}

static const arabic_form *_form(char32_t c)
{
    // isolated, final, initial, medial. A zero form means that connection is
    // unavailable. Presentation forms keep Arabic joined in Crawl's simple
    // cell renderers, which do not provide a full bidi/shaping engine.
    static const unordered_map<char32_t, arabic_form> forms =
    {
        { 0x0621, { 0xFE80, 0,      0,      0      } }, // hamza
        { 0x0622, { 0xFE81, 0xFE82, 0,      0      } },
        { 0x0623, { 0xFE83, 0xFE84, 0,      0      } },
        { 0x0624, { 0xFE85, 0xFE86, 0,      0      } },
        { 0x0625, { 0xFE87, 0xFE88, 0,      0      } },
        { 0x0626, { 0xFE89, 0xFE8A, 0xFE8B, 0xFE8C } },
        { 0x0627, { 0xFE8D, 0xFE8E, 0,      0      } },
        { 0x0628, { 0xFE8F, 0xFE90, 0xFE91, 0xFE92 } },
        { 0x0629, { 0xFE93, 0xFE94, 0,      0      } },
        { 0x062A, { 0xFE95, 0xFE96, 0xFE97, 0xFE98 } },
        { 0x062B, { 0xFE99, 0xFE9A, 0xFE9B, 0xFE9C } },
        { 0x062C, { 0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0 } },
        { 0x062D, { 0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4 } },
        { 0x062E, { 0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8 } },
        { 0x062F, { 0xFEA9, 0xFEAA, 0,      0      } },
        { 0x0630, { 0xFEAB, 0xFEAC, 0,      0      } },
        { 0x0631, { 0xFEAD, 0xFEAE, 0,      0      } },
        { 0x0632, { 0xFEAF, 0xFEB0, 0,      0      } },
        { 0x0633, { 0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4 } },
        { 0x0634, { 0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8 } },
        { 0x0635, { 0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC } },
        { 0x0636, { 0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0 } },
        { 0x0637, { 0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4 } },
        { 0x0638, { 0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8 } },
        { 0x0639, { 0xFEC9, 0xFECA, 0xFECB, 0xFECC } },
        { 0x063A, { 0xFECD, 0xFECE, 0xFECF, 0xFED0 } },
        { 0x0641, { 0xFED1, 0xFED2, 0xFED3, 0xFED4 } },
        { 0x0642, { 0xFED5, 0xFED6, 0xFED7, 0xFED8 } },
        { 0x0643, { 0xFED9, 0xFEDA, 0xFEDB, 0xFEDC } },
        { 0x0644, { 0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0 } },
        { 0x0645, { 0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4 } },
        { 0x0646, { 0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8 } },
        { 0x0647, { 0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC } },
        { 0x0648, { 0xFEED, 0xFEEE, 0,      0      } },
        { 0x0649, { 0xFEEF, 0xFEF0, 0,      0      } },
        { 0x064A, { 0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4 } },
        { 0x067E, { 0xFB56, 0xFB57, 0xFB58, 0xFB59 } }, // peh
        { 0x0686, { 0xFB7A, 0xFB7B, 0xFB7C, 0xFB7D } }, // tcheh
        { 0x06A4, { 0xFB6A, 0xFB6B, 0xFB6C, 0xFB6D } }, // veh
        { 0x06AF, { 0xFB92, 0xFB93, 0xFB94, 0xFB95 } }, // gaf
    };
    return map_find(forms, c);
}

static bool _combining_mark(char32_t c)
{
    return (c >= 0x0610 && c <= 0x061A)
           || (c >= 0x064B && c <= 0x065F)
           || c == 0x0670
           || (c >= 0x06D6 && c <= 0x06ED);
}

static bool _joins_previous(char32_t c)
{
    if (c == 0x0640) // tatweel
        return true;
    const arabic_form *form = _form(c);
    return form && form->final;
}

static bool _joins_next(char32_t c)
{
    if (c == 0x0640)
        return true;
    const arabic_form *form = _form(c);
    return form && form->initial;
}

static bool _strong_ltr(char32_t c)
{
    return (c >= '0' && c <= '9')
           || (c >= 'A' && c <= 'Z')
           || (c >= 'a' && c <= 'z');
}

static bool _strong_rtl(char32_t c)
{
    return _form(c) || c == 0x0640
           || (c >= 0xFB50 && c <= 0xFDFF)
           || (c >= 0xFE70 && c <= 0xFEFF);
}

static void _preserve_ltr_runs(vector<glyph_cluster> &clusters)
{
    // Crawl draws cells left-to-right, so the whole Arabic line is reversed.
    // Reverse embedded Latin/number runs first so names and numbers survive
    // that final reversal in their natural order.
    vector<int> directions(clusters.size(), 0);
    for (size_t i = 0; i < clusters.size(); ++i)
    {
        if (_strong_ltr(clusters[i].base))
            directions[i] = 1;
        else if (_strong_rtl(clusters[i].base))
            directions[i] = -1;
    }
    for (size_t i = 0; i < directions.size(); ++i)
    {
        if (directions[i])
            continue;
        int previous = 0;
        int next = 0;
        for (size_t p = i; p > 0 && !previous; --p)
            previous = directions[p - 1];
        for (size_t n = i + 1; n < directions.size() && !next; ++n)
            next = directions[n];
        directions[i] = previous == next ? previous
                         : previous ? previous : next;
    }
    for (size_t start = 0; start < directions.size();)
    {
        if (directions[start] != 1)
        {
            ++start;
            continue;
        }
        size_t end = start + 1;
        while (end < directions.size() && directions[end] == 1)
            ++end;
        reverse(clusters.begin() + start, clusters.begin() + end);
        start = end;
    }
}

static string _encode(const vector<glyph_cluster> &clusters)
{
    string result;
    char buffer[5];
    for (auto it = clusters.rbegin(); it != clusters.rend(); ++it)
    {
        int length = wctoutf8(buffer, it->base);
        result.append(buffer, length);
        for (char32_t mark : it->marks)
        {
            length = wctoutf8(buffer, mark);
            result.append(buffer, length);
        }
    }
    return result;
}

static string _arabic_visual(const string &logical)
{
    vector<glyph_cluster> clusters;
    const char *cursor = logical.c_str();
    char32_t codepoint;
    while (int length = utf8towc(&codepoint, cursor))
    {
        cursor += length;
        if (_combining_mark(codepoint) && !clusters.empty())
            clusters.back().marks.push_back(codepoint);
        else
            clusters.push_back({ codepoint, {} });
    }

    // Determine joins before replacing base letters with presentation forms;
    // the lookup table is intentionally keyed by normal Arabic codepoints.
    vector<bool> joins_previous(clusters.size(), false);
    vector<bool> joins_next(clusters.size(), false);
    for (size_t i = 0; i < clusters.size(); ++i)
    {
        joins_previous[i] = i > 0
                            && _joins_next(clusters[i - 1].base)
                            && _joins_previous(clusters[i].base);
        joins_next[i] = i + 1 < clusters.size()
                        && _joins_next(clusters[i].base)
                        && _joins_previous(clusters[i + 1].base);
    }

    for (size_t i = 0; i < clusters.size(); ++i)
    {
        const arabic_form *form = _form(clusters[i].base);
        if (!form)
            continue;
        if (joins_previous[i] && joins_next[i] && form->medial)
            clusters[i].base = form->medial;
        else if (joins_previous[i] && form->final)
            clusters[i].base = form->final;
        else if (joins_next[i] && form->initial)
            clusters[i].base = form->initial;
        else
            clusters[i].base = form->isolated;
    }
    _preserve_ltr_runs(clusters);
    return _encode(clusters);
}

static string _escaped(const string &text)
{
    return replace_all(text, "<", "<<");
}

static string _styled(const string &text, int group, int word)
{
    string result = _escaped(text);
    const string foreground = word
        ? unit_colours[(group * 3 + word - 1) % ARRAYSZ(unit_colours)]
        : "lightgrey";
    result = "<" + foreground + ">" + result
             + "</" + foreground + ">";
    return result;
}

enum class narration_layer
{
    arabic,
    romanization,
    english,
};

static string _capture_text(const string &capture, narration_layer layer)
{
    if (layer == narration_layer::english)
        return capture;
    const auto found = terms.find(_normalise_english(capture));
    if (found == terms.end())
        return capture;
    return layer == narration_layer::arabic ? found->second.arabic
                                            : found->second.romanization;
}

static string _expand(const string &text, const vector<string> &captures,
                      narration_layer layer)
{
    string result;
    for (size_t i = 0; i < text.size();)
    {
        if (text[i] != '{')
        {
            result += text[i++];
            continue;
        }
        const size_t close = text.find('}', i + 1);
        if (close == string::npos)
        {
            result += text[i++];
            continue;
        }
        const string number = text.substr(i + 1, close - i - 1);
        const int capture = atoi(number.c_str());
        if (capture > 0 && capture <= static_cast<int>(captures.size()))
        {
            result += _capture_text(captures[capture - 1], layer);
            i = close + 1;
        }
        else
            result += text[i++];
    }
    return result;
}

static string _render_entry(const narration_entry &entry,
                            const vector<string> &captures = {})
{
    string arabic;
    string romanization;
    string english;

    // Arabic uses visual RTL segment order for Crawl's cell-based console and
    // local Tiles renderers. Segment IDs, not these array positions, select
    // both semantic backgrounds and synchronized word tints.
    for (size_t reverse = entry.arabic.size(); reverse > 0; --reverse)
    {
        const size_t i = reverse - 1;
        const narration_segment &segment = entry.arabic[i];
        const string expanded = _expand(segment.text, captures,
                                        narration_layer::arabic);
        arabic += _styled(_arabic_visual(expanded), segment.group,
                          segment.word);
        if (i)
            arabic += _styled(segment.separator,
                              entry.arabic[i - 1].group == segment.group
                                  ? segment.group : 0,
                              0);
    }
    for (size_t i = 0; i < entry.romanization.size(); ++i)
    {
        const narration_segment &segment = entry.romanization[i];
        if (!segment.separator.empty())
            romanization += _styled(segment.separator,
                                    i && entry.romanization[i - 1].group
                                              == segment.group
                                        ? segment.group : 0,
                                    0);
        romanization += _styled(
            _expand(segment.text, captures, narration_layer::romanization),
            segment.group, segment.word);
    }
    for (size_t i = 0; i < entry.english.size(); ++i)
    {
        const narration_segment &segment = entry.english[i];
        if (!segment.separator.empty())
            english += _styled(segment.separator,
                               i && entry.english[i - 1].group == segment.group
                                   ? segment.group : 0,
                               0);
        english += _styled(
            _expand(segment.text, captures, narration_layer::english),
            segment.group, segment.word);
    }
    if (entry.flat)
        return arabic + " " + romanization + " " + english + "\n";
    return arabic + "\n" + romanization + "\n" + english + "\n\n";
}

static const narration_entry *_find_pattern(const string &english,
                                            vector<string> &captures)
{
    static const vector<narration_entry> empty;
    const auto keyed = pattern_entries.find(_lookup_key(english));
    const auto unkeyed = pattern_entries.find("");
    const vector<narration_entry> *groups[] =
    {
        keyed == pattern_entries.end() ? &empty : &keyed->second,
        unkeyed == pattern_entries.end() ? &empty : &unkeyed->second,
    };
    for (const vector<narration_entry> *group : groups)
    {
        for (const narration_entry &entry : *group)
        {
            smatch match;
            if (!regex_match(english, match, entry.pattern))
                continue;
            captures.clear();
            for (size_t i = 1; i < match.size(); ++i)
                captures.push_back(match[i].str());
            return &entry;
        }
    }
    return nullptr;
}

static void _log_missing(const string &english, msg_channel_type channel)
{
    if (!Options.arabic_narration_log_missing
        || !logged_missing.insert(english).second)
    {
        return;
    }

    // This is a plain editor-facing queue, not a Crawl save package. Using
    // get_savedir_filename() would sanitize the name and append SAVE_SUFFIX.
    const string path =
        savedir_versioned_path("narration-missing-ar-JO.txt");
    ofstream out(path.c_str(), ios::out | ios::app | ios::binary);
    if (out)
        out << channel_to_str(channel) << '\t' << english << '\n';
}

static bool _find_narration(const string &english,
                            const narration_entry *&entry,
                            vector<string> &captures)
{
    if (!_load_catalog())
        return false;
    const auto found = entries.find(english);
    if (found != entries.end())
    {
        entry = &found->second;
        return true;
    }
    entry = _find_pattern(english, captures);
    return entry != nullptr;
}
}

bool render_arabic_narration(const string &message,
                             msg_channel_type channel,
                             string &output)
{
    if (!Options.arabic_narration || !crawl_state.game_started
        || crawl_state.game_is_tutorial()
        || !_eligible_channel(channel))
        return false;

    const string english = _normalise_english(message);
    vector<string> captures;
    const narration_entry *entry = nullptr;
    if (_find_narration(english, entry, captures))
        output = _render_entry(*entry, captures);
    else
    {
        _log_missing(english, channel);
        return false;
    }
    return true;
}

void log_arabic_narration(const string &message, msg_channel_type channel)
{
    if (!Options.arabic_narration_session_log || !crawl_state.game_started
        || crawl_state.game_is_tutorial())
        return;
    switch (channel)
    {
    case MSGCH_PROMPT:
    case MSGCH_ERROR:
    case MSGCH_DIAGNOSTICS:
    case MSGCH_DGL_MESSAGE:
        return;
    default:
        break;
    }
    const string english = _normalise_english(message);
    if (english.empty())
        return;
    vector<string> captures;
    const narration_entry *entry = nullptr;
    const bool covered = _find_narration(english, entry, captures);
    const string path = catpath(SysEnv.crawl_base,
                                "narration-session-ar-JO.txt");
    ios_base::openmode mode = ios::out | ios::app | ios::binary;
    if (!session_file_truncated)
    {
        mode = ios::out | ios::trunc | ios::binary;
        session_file_truncated = true;
    }
    ofstream out(path.c_str(), mode);
    if (out)
        out << channel_to_str(channel) << '\t'
            << (covered ? "covered" : "uncovered") << '\t'
            << (covered && entry ? entry->id : "") << '\t'
            << english << '\n';
}
