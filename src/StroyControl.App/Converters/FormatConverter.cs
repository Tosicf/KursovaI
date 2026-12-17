using System.Globalization;
using System.Windows.Data;
using StroyControl.App.Localization;

namespace StroyControl.App.Converters;

/// <summary>
/// Подставляет значение в формат, заданный параметром-строкой. Формат переводится
/// словарём текущего языка, поэтому подписи вида «Отклонение по сметам: {0:N1} %»
/// не остаются русскими в английском и белорусском интерфейсе.
/// <code>&lt;TextBlock Text="{Binding Value, Converter={StaticResource Format},
///     ConverterParameter='Отклонение по сметам: {0:N1} %'}" /&gt;</code>
/// </summary>
public sealed class FormatConverter : IValueConverter
{
    public object Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
    {
        var format = parameter is string text ? L.T(text) : "{0}";
        if (value is null) return string.Empty;

        try
        {
            return string.Format(LocalizationService.Instance.DateCulture, format, value);
        }
        catch (FormatException)
        {
            return string.Format(CultureInfo.InvariantCulture, "{0} {1}", format, value);
        }
    }

    public object ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture) =>
        throw new NotSupportedException();
}
