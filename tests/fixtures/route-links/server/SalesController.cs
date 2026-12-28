[Route("ItemTransactions-Sales")]
public class SalesController : ControllerBase
{
    [HttpPost]
    [CheckPermission(1)]
    public Task<IActionResult> Create(Command command) => Send(command);

    [HttpPut("{id}")]
    public Task<IActionResult> Edit(int id, Command command) => Send(command);

    // [HttpDelete("purge-all")]
    // public Task<IActionResult> Purge() => Send(new Purge());

    /* [HttpGet("legacy-report")]
       public Task<IActionResult> Legacy() => Ok(); */
}
