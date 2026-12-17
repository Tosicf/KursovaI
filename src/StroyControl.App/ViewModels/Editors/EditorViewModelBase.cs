using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using StroyControl.App.Localization;

namespace StroyControl.App.ViewModels.Editors;

/// <summary>
/// Базовая модель диалога редактирования. Диалог только проверяет введённые данные
/// и возвращает результат; сохранение в БД выполняет страница — так проще
/// реализовать оптимистичное обновление списка с откатом при ошибке.
/// </summary>
public abstract partial class EditorViewModelBase : ObservableObject
{
    [ObservableProperty]
    private string? errorMessage;

    public event EventHandler<bool>? CloseRequested;

    public abstract string Title { get; }

    public virtual string SaveText => L.T("Сохранить");

    public virtual double PreferredWidth => 620;

    public virtual double ContentMaxHeight => 540;

    /// <summary>
    /// Верхняя граница дат документов: будущие даты выбирать нельзя — документ
    /// фиксирует уже наступившее событие. Свойство связывается с полем даты
    /// (<c>Controls.DateField</c>) в режиме TwoWay, поэтому оно записываемое.
    /// </summary>
    public DateTime MaxDate { get; set; } = DateTime.Today;

    /// <summary>Проверка введённых данных. null — данные корректны.</summary>
    protected abstract string? Validate();

    [RelayCommand]
    private void Save()
    {
        var error = Validate();
        if (error is not null)
        {
            ErrorMessage = error;
            return;
        }

        CloseRequested?.Invoke(this, true);
    }

    [RelayCommand]
    private void Cancel() => CloseRequested?.Invoke(this, false);
}
