var app = builder.Build();
var stock = app.MapGroup("/api/stock-items");
stock.MapGet("/balances", () => Results.Ok());
stock.MapDelete("/{id}", (int id) => Results.Ok());
app.MapGroup("/api/print-center").MapPost("/jobs", () => Results.Ok());
app.Run();
