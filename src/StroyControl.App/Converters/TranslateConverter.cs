using System.Globalization;
using System.Windows.Data;
using StroyControl.App.Localization;

namespace StroyControl.App.Converters;

/// <summary>
/// Переводит строку по словарю текущего языка. Используется для значений, которые
/// нельзя перевести на месте: фильтры и заголовки, собранные моделью представления.
/// Неизвестная строка (название объекта, поставщик, материал) возвращается как есть.
/// </summary>
public sealed class TranslateConverter : IValueConverter
{
    public object Convert(object? value, Type targetType, object? parameter, CultureInfo culture) =>
        value is string text ? L.T(text) : value ?? string.Empty;

    public object ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture) =>
        value ?? string.Empty;
}
