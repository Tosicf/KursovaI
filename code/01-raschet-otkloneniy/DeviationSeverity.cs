// src/StroyControl.Core/Enums/DeviationSeverity.cs
// Листинг 3.3, таблица 3.2 пояснительной записки «СтройКонтроль».
// Файл можно править напрямую: он повторяет код рабочего решения.
// ------------------------------------------------------------------
using System.ComponentModel;

namespace StroyControl.Core.Enums;

/// <summary>Степень критичности отклонения факта от сметы.</summary>
public enum DeviationSeverity
{
    [Description("В норме")]
    Normal = 0,

    [Description("Внимание")]
    Warning = 1,

    [Description("Критично")]
    Critical = 2
}
