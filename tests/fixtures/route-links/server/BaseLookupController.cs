public abstract class BaseLookupController<T> : ControllerBase
{
    [HttpGet("lookup-list")]
    public Task<IActionResult> Lookup() => Ok();

    [HttpDelete("{id}")]
    public virtual Task<IActionResult> Delete(int id) => Ok();
}
