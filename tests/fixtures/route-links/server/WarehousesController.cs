[Route("api/store-houses")]
public class StoreHousesController : BaseLookupController<StoreHouse>
{
    [HttpPost("[action]")]
    public Task<IActionResult> Merge() => Ok();
}
