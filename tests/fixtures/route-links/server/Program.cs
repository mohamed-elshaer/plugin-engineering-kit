var app = builder.Build();
app.MapGet("/health-check", () => Results.Ok());
app.MapPost("/api/print-jobs", (PrintJob job) => Results.Accepted());
var note = "see http://example.test/docs";
app.Run();
