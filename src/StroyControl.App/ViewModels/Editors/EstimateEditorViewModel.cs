using CommunityToolkit.Mvvm.ComponentModel;
using StroyControl.Core.Entities;
using StroyControl.Core.Enums;
using StroyControl.App.Localization;

namespace StroyControl.App.ViewModels.Editors;

public sealed partial class EstimateEditorViewModel : EditorViewModelBase
{
    private readonly Estimate? _source;

    public EstimateEditorViewModel(Estimate? source, IReadOnlyList<Project> projects)
    {
        _source = source;
        Projects = projects;

        Number = source?.Number ?? $"СМ-{DateTime.Now:yy}-{DateTime.Now:MMdd}";
        Name = source?.Name ?? string.Empty;
        SelectedProject = projects.FirstOrDefault(p => p.Id == source?.ProjectId) ?? projects.FirstOrDefault();
        Date = source?.Date ?? DateTime.Today;
        Note = source?.Note;
        MarkupPercent = source?.MarkupPercent ?? 10m;
        ProfitPercent = source?.ProfitPercent ?? 12m;
        LaborSharePercent = source?.LaborSharePercent ?? 35m;
    }

    public override string Title => _source is null ? L.T("Новая смета") : L.T("Редактирование сметы");

    public IReadOnlyList<Project> Projects { get; }

    [ObservableProperty]
    private string number;

    [ObservableProperty]
    private string name;

    [ObservableProperty]
    private Project? selectedProject;

    /// <summary>Дата сметы — определяет месяц, в котором документ показывается в списках.</summary>
    [ObservableProperty]
    private DateTime date;

    [ObservableProperty]
    private string? note;

    /// <summary>Наценка на цену материала, % (закладывается в «цену с наценкой» отчёта).</summary>
    [ObservableProperty]
    private decimal markupPercent;

    /// <summary>Прибыль, % от стоимости позиции.</summary>
    [ObservableProperty]
    private decimal profitPercent;

    /// <summary>Доля зарплаты рабочих в стоимости работ, %.</summary>
    [ObservableProperty]
    private decimal laborSharePercent;

    protected override string? Validate()
    {
        if (string.IsNullOrWhiteSpace(Number)) return L.T("Укажите номер сметы.");
        if (string.IsNullOrWhiteSpace(Name)) return L.T("Укажите наименование сметы.");
        if (SelectedProject is null) return L.T("Выберите строительный объект.");
        if (Date.Date > MaxDate) return L.T("Дата сметы не может быть в будущем.");
        if (MarkupPercent is < 0m or > 100m) return L.T("Наценка должна быть в пределах 0–100 %.");
        if (ProfitPercent is < 0m or > 100m) return L.T("Прибыль должна быть в пределах 0–100 %.");
        if (LaborSharePercent is < 0m or > 100m) return L.T("Доля зарплаты рабочих должна быть в пределах 0–100 %.");
        return null;
    }

    public Estimate BuildEntity() => new()
    {
        Id = _source?.Id ?? 0,
        RowVersion = _source?.RowVersion ?? 0,
        CreatedAt = _source?.CreatedAt ?? DateTime.UtcNow,
        Number = Number.Trim(),
        Name = Name.Trim(),
        ProjectId = SelectedProject?.Id ?? 0,
        Date = this.Date.Date,
        // Состояние документа меняется только командами «Подтвердить» и «В архив»:
        // новая смета всегда создаётся черновиком, а у существующей сохраняется текущий статус.
        Status = _source?.Status ?? EstimateStatus.Draft,
        Note = string.IsNullOrWhiteSpace(Note) ? null : Note.Trim(),
        MarkupPercent = MarkupPercent,
        ProfitPercent = ProfitPercent,
        LaborSharePercent = LaborSharePercent
    };
}
