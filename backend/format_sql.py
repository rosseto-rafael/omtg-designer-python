import re


def validate_length_name(name):
    return name if len(name) <= 20 else name[:20]


def to_string_with_token_separator(lst):
    return to_string_full(lst, ",", "", "", "'")


def to_string(lst, prefix=None):
    if prefix is not None:
        return to_string_full(lst, ",", prefix, "_", "")
    return to_string_full(lst, ",", "", "", "")


def to_string_with_prefix(lst, prefix):
    return to_string_full(lst, ",", prefix, "_", "")


def to_string_mask(lst):
    return to_string_full(lst, "+", "", "", "")


def to_string_full(lst, separator, prefix, prefix_separator, token_separator):
    output = ""
    for i in range(len(lst)):
        if i == len(lst) - 1:
            output += prefix + prefix_separator + token_separator + lst[i] + token_separator
        else:
            output += prefix + prefix_separator + token_separator + lst[i] + token_separator + separator
    return output


def columns_to_string(lst):
    output = ""
    for i in range(len(lst)):
        output += "' " + lst[i] + " = '||" + lst[i]
        if i < len(lst) - 1:
            output += "||"
    return output


def columns_to_string_with_fallback(lst):
    if not lst:
        return "'ctid = ' || ctid::text"
    return columns_to_string(lst)


def columns_to_string2(lst, prefix1, prefix2):
    if prefix2 != "":
        prefix2 += "_"
    output = ""
    for i in range(len(lst)):
        output += lst[i] + " = '||" + prefix1 + prefix2 + lst[i] + "||' "
    return output


def columns_to_format_string(lst):
    output = ""
    for i in range(len(lst)):
        output += lst[i] + " = %"
        if i < len(lst) - 1:
            output += ", "
    return output


def columns_to_args_list(lst, prefix1, prefix2):
    if prefix2 != "":
        prefix2 += "_"
    output = ""
    for i in range(len(lst)):
        output += prefix1 + prefix2 + lst[i]
        if i < len(lst) - 1:
            output += ", "
    return output


def keys_to_string_postgis(sub_class_table_keys, prefix):
    output = ""
    if prefix != "":
        prefix += "_"
    for k in range(len(sub_class_table_keys)):
        k1 = "NEW." + prefix + sub_class_table_keys[k]
        k2 = "sub." + prefix + sub_class_table_keys[k]
        if k == len(sub_class_table_keys) - 1:
            output += k1 + " = " + k2
        else:
            output += k1 + " = " + k2 + " AND "
    return output


def replace_all(main, regex, replacement):
    return re.sub(re.escape(regex), replacement, main)


def replace(main, old, new):
    return main.replace(old, new)


def table_to_string(sub_classes_table_names, actual_sub_class=""):
    if isinstance(sub_classes_table_names, str):
        return sub_classes_table_names + " sub"
    output = ""
    cont = 1
    for i in range(len(sub_classes_table_names)):
        if sub_classes_table_names[i].lower() != actual_sub_class.lower():
            output += sub_classes_table_names[i] + " sub" + str(cont)
            cont += 1
            if i < len(sub_classes_table_names) - 1:
                output += ", "
        elif i == len(sub_classes_table_names) - 1:
            output = output[:-2]
    return output


table_to_string_single = table_to_string


def keys_to_string(sub_class_table_keys, prefix_or_n=None, prefix1=None, prefix2=None):
    if prefix1 is not None:
        return keys_to_string_multi(sub_class_table_keys, prefix_or_n, prefix1, prefix2)
    prefix = prefix_or_n if prefix_or_n is not None else ""
    output = ""
    if prefix != "":
        prefix += "_"
    for k in range(len(sub_class_table_keys)):
        k1 = ":NEW." + prefix + sub_class_table_keys[k]
        k2 = "sub." + prefix + sub_class_table_keys[k]
        if k == len(sub_class_table_keys) - 1:
            output += k1 + " = " + k2
        else:
            output += k1 + " = " + k2 + " AND "
    return output


def keys_to_string_multi(sub_class_table_keys, n_sub_classes, prefix1, prefix2):
    output = ""
    if prefix1 != "":
        prefix1 += "_"
    if prefix2 != "":
        prefix2 += "_"
    for i in range(n_sub_classes):
        for k in range(len(sub_class_table_keys)):
            k1 = ":NEW." + prefix2 + sub_class_table_keys[k]
            k2 = "sub" + str(i + 1) + "." + prefix1 + sub_class_table_keys[k]
            if k == 0:
                output += "("
            if k == len(sub_class_table_keys) - 1 and i == n_sub_classes - 1:
                output += k1 + " = " + k2 + ")"
            elif k == len(sub_class_table_keys) - 1:
                output += k1 + " = " + k2 + ") OR "
            else:
                output += k1 + " = " + k2 + " AND "
    return output


class FormatSQL:
    """Compatibility wrapper providing class-method access to all format_sql functions."""

    @staticmethod
    def validateLengthName(name):
        return validate_length_name(name)

    validate_length_name = validateLengthName

    @staticmethod
    def toStringWithTokenSeparator(lst):
        return to_string_with_token_separator(lst)

    to_string_with_token_separator = toStringWithTokenSeparator

    @staticmethod
    def toString(lst, prefix=None):
        return to_string(lst, prefix)

    to_string = toString

    @staticmethod
    def toStringMask(lst):
        return to_string_mask(lst)

    to_string_mask = toStringMask

    @staticmethod
    def columnsToString(lst):
        return columns_to_string(lst)

    columns_to_string = columnsToString

    @staticmethod
    def columnsToString2(lst, prefix1, prefix2):
        return columns_to_string2(lst, prefix1, prefix2)

    columns_to_string2 = columnsToString2

    @staticmethod
    def columnsToFormatString(lst):
        return columns_to_format_string(lst)

    columns_to_format_string = columnsToFormatString

    @staticmethod
    def columnsToArgsList(lst, prefix1, prefix2):
        return columns_to_args_list(lst, prefix1, prefix2)

    columns_to_args_list = columnsToArgsList

    @staticmethod
    def keysToStringPostgis(keys, prefix):
        return keys_to_string_postgis(keys, prefix)

    keys_to_string_postgis = keysToStringPostgis

    @staticmethod
    def replaceAll(main, regex, replacement):
        return replace_all(main, regex, replacement)

    @staticmethod
    def replace(main, old, new):
        return replace(main, old, new)

    @staticmethod
    def tableToString(sub_classes_table_names, actual_sub_class=""):
        return table_to_string(sub_classes_table_names, actual_sub_class)

    table_to_string = tableToString

    @staticmethod
    def keysToString(sub_class_table_keys, prefix_or_n=None, prefix1=None, prefix2=None):
        return keys_to_string(sub_class_table_keys, prefix_or_n, prefix1, prefix2)

    keys_to_string = keysToString
